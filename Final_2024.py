import cv2
import re
import os
import pandas as pd
from paddleocr import PaddleOCR

# ================= CONFIG ================= #

INPUT_DIR = "2025"
OUTPUT_DIR = "output"

SUCCESS_FILE = f"{OUTPUT_DIR}/2025.xlsx"
FAILED_FILE = f"{OUTPUT_DIR}/nirf_scores_failed_2025.xlsx"

COLUMNS = [
    "SS","FSR","FQE","FRU",
    "PU","QP","IPR","FPPP",
    "GPH","GUE","MS","GPHD",
    "RD","WD","ESCS","PCS","PR"
]

# FIXED SCORE ROW COORDINATES (YOU PROVIDED)
X_START, Y_START = 160, 403
X_END, Y_END     = 1910, 433

NUMBER_PATTERN = re.compile(r"\d+\.\d{2}")

ocr = PaddleOCR(
    lang="en",
    use_angle_cls=False,
    show_log=False
)

# ========================================= #

def crop_score_row(img):
    """
    Hard crop ONLY the SCORE row
    """
    return img[Y_START:Y_END, X_START:X_END]


def extract_scores_from_row(ocr_result):
    values = []

    for box, (text, _) in ocr_result:
        matches = NUMBER_PATTERN.findall(text)
        values.extend(matches)

    values = [float(v) for v in values]

    if len(values) != 17:
        return None, f"Expected 17 values, got {len(values)}", values

    return dict(zip(COLUMNS, values)), None, values


def process_image(image_path):
    img = cv2.imread(image_path)
    if img is None:
        return None, "Image not readable", None

    cropped = crop_score_row(img)
    ocr_result = ocr.ocr(cropped)

    if not ocr_result or not ocr_result[0]:
        return None, "OCR returned empty result", None

    return extract_scores_from_row(ocr_result[0])


# ================= MAIN ================= #

os.makedirs(OUTPUT_DIR, exist_ok=True)

success_rows = []
failed_rows = []

for file in os.listdir(INPUT_DIR):
    if file.lower().endswith((".png", ".jpg", ".jpeg")):
        path = os.path.join(INPUT_DIR, file)
        print(f"🔍 Processing: {file}")

        result, error, debug = process_image(path)

        if result:
            result["Institute_Image"] = file
            success_rows.append(result)
        else:
            failed_rows.append({
                "Institute_Image": file,
                "Failure_Reason": error,
                "Extracted_Debug": debug
            })

# ================= SAVE ================= #

if success_rows:
    pd.DataFrame(success_rows).to_excel(SUCCESS_FILE, index=False)
    print(f"\n✅ Success file saved → {SUCCESS_FILE}")

if failed_rows:
    pd.DataFrame(failed_rows).to_excel(FAILED_FILE, index=False)
    print(f"⚠️ Failed file saved → {FAILED_FILE}")

print("\n🎯 DONE")
