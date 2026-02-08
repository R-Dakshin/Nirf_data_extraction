import cv2
import re
import os
import pandas as pd
import numpy as np
from paddleocr import PaddleOCR

# ================= CONFIG ================= #

INPUT_DIR = "2023"
OUTPUT_DIR = "output"

SUCCESS_FILE = f"{OUTPUT_DIR}/2023.xlsx"
FAILED_FILE = f"{OUTPUT_DIR}/nirf_scores_failed_2023.xlsx"

COLUMNS = [
    "SS","FSR","FQE","FRU",
    "PU","QP","IPR","FPPP",
    "GPH","GUE","MS","GPHD",
    "RD","WD","ESCS","PCS","PR"
]

NUMBER_PATTERN = re.compile(r"\b\d+\.\d{2}\b")

ocr = PaddleOCR(
    lang="en",
    use_angle_cls=False,
    show_log=False
)

# ========================================= #

def crop_table_area(img):
    h, w, _ = img.shape
    return img[int(h * 0.55):h, 0:w]


def extract_subcategory_scores(ocr_results):
    values = []

    for box, (text, _) in ocr_results:
        for match in NUMBER_PATTERN.finditer(text):
            x_center = int(np.mean([p[0] for p in box]))
            y_center = int(np.mean([p[1] for p in box]))
            values.append((y_center, x_center, float(match.group())))

    if not values:
        return None, "No decimal values detected", []

    # sort by Y (top → bottom)
    values.sort(key=lambda x: x[0])

    # group into rows
    rows = []
    current = [values[0]]

    for item in values[1:]:
        if abs(item[0] - current[-1][0]) < 15:
            current.append(item)
        else:
            rows.append(current)
            current = [item]

    rows.append(current)

    # pick TOP numeric row (Score row)
    score_row = rows[0]
    score_row.sort(key=lambda x: x[1])

    scores = [v for _, _, v in score_row]

    if len(scores) != 17:
        return None, f"Expected 17 scores, got {len(scores)}", scores

    return scores, None, scores


def process_image(image_path):
    img = cv2.imread(image_path)
    if img is None:
        return None, "Image not readable", None

    cropped = crop_table_area(img)
    ocr_result = ocr.ocr(cropped)

    if not ocr_result or not ocr_result[0]:
        return None, "OCR returned empty result", None

    scores, error, debug_scores = extract_subcategory_scores(ocr_result[0])

    if error:
        return None, error, debug_scores

    return dict(zip(COLUMNS, scores)), None, scores


# ================= MAIN ================= #

success_rows = []
failed_rows = []

os.makedirs(OUTPUT_DIR, exist_ok=True)

for file in os.listdir(INPUT_DIR):
    if file.lower().endswith((".png", ".jpg", ".jpeg")):
        path = os.path.join(INPUT_DIR, file)
        print(f"🔍 Processing: {file}")

        result, error, debug_scores = process_image(path)

        if result:
            result["Institute_Image"] = file
            success_rows.append(result)
        else:
            failed_rows.append({
                "Institute_Image": file,
                "Failure_Reason": error,
                "Extracted_Values_Debug": debug_scores
            })

# ===== Save Outputs ===== #

if success_rows:
    pd.DataFrame(success_rows).to_excel(SUCCESS_FILE, index=False)
    print(f"\n✅ Success file saved → {SUCCESS_FILE}")

if failed_rows:
    pd.DataFrame(failed_rows).to_excel(FAILED_FILE, index=False)
    print(f"⚠️ Failed file saved → {FAILED_FILE}")

if not success_rows and not failed_rows:
    print("\n❌ No images processed")
