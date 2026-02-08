import cv2
import re
import os
import pandas as pd
import numpy as np
from paddleocr import PaddleOCR

# ================= CONFIG ================= #

INPUT_DIR = "nirf_images"
OUTPUT_FILE = "output/nirf_scores.xlsx"

COLUMNS = [
    "SS","FSR","FQE","FRU",
    "PU","QP","IPR","FPPP",
    "GPH","GUE","MS","GPHD",
    "RD","WD","ESCS","PCS","PR"
]

NUMBER_PATTERN = re.compile(r"\b\d+\.\d{2}\b")

# PaddleOCR init
ocr = PaddleOCR(
    use_textline_orientation=True,
    lang="en"
)

# ========================================= #

def crop_table_area(img):
    """
    Crop bottom part where table exists.
    Assumes consistent layout across images.
    """
    h, w, _ = img.shape
    return img[int(h * 0.55):h, 0:w]


def group_by_rows(ocr_results, y_threshold=10):
    """
    Group OCR boxes by Y-axis (row-wise)
    """
    rows = []
    for box, (text, _) in ocr_results:
        y_center = int(np.mean([p[1] for p in box]))
        rows.append((y_center, text))

    rows.sort(key=lambda x: x[0])

    grouped = []
    current_row = [rows[0]]

    for item in rows[1:]:
        if abs(item[0] - current_row[-1][0]) < y_threshold:
            current_row.append(item)
        else:
            grouped.append(current_row)
            current_row = [item]

    grouped.append(current_row)
    return grouped


def extract_score_row(grouped_rows):
    """
    Find row containing 'Score' and extract decimals
    """
    for row in grouped_rows:
        texts = [t for _, t in row]
        joined = " ".join(texts).lower()

        if "score" in joined:
            numbers = NUMBER_PATTERN.findall(joined)
            if len(numbers) == 17:
                return [float(n) for n in numbers]

    return None


def process_image(image_path):
    img = cv2.imread(image_path)
    if img is None:
        return None

    cropped = crop_table_area(img)
    ocr_result = ocr.ocr(cropped)

    if not ocr_result or not ocr_result[0]:
        return None

    grouped_rows = group_by_rows(ocr_result[0])
    score_values = extract_score_row(grouped_rows)

    if score_values is None:
        print(f"❌ Score row not found in {image_path}")
        return None

    return dict(zip(COLUMNS, score_values))


# ================= MAIN ================= #

all_rows = []

for file in os.listdir(INPUT_DIR):
    if file.lower().endswith((".png", ".jpg", ".jpeg")):
        path = os.path.join(INPUT_DIR, file)
        print(f"🔍 Processing: {file}")

        data = process_image(path)
        if data:
            data["Institute_Image"] = file
            all_rows.append(data)

if all_rows:
    df = pd.DataFrame(all_rows)
    os.makedirs("output", exist_ok=True)
    df.to_excel(OUTPUT_FILE, index=False)
    print(f"\n✅ Extraction complete → {OUTPUT_FILE}")
else:
    print("\n❌ No valid Score rows extracted")
