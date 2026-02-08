# NIRF Rankings Data Extraction Project

A comprehensive Python project for extracting and processing National Institutional Ranking Framework (NIRF) engineering rankings data from the official NIRF website. The project downloads ranking pages, extracts institute information, retrieves ranking images, and uses OCR to extract detailed scoring metrics.

## 📋 Table of Contents

- [Project Overview](#project-overview)
- [Architecture & Workflow](#architecture--workflow)
- [Project Structure](#project-structure)
- [Scripts Documentation](#scripts-documentation)
- [Metrics/Columns Explained](#metricscolumns-explained)
- [Installation & Setup](#installation--setup)
- [Usage Guide](#usage-guide)
- [Output Files](#output-files)
- [Requirements](#requirements)
- [Troubleshooting](#troubleshooting)

## 🎯 Project Overview

This project automates the extraction and processing of NIRF engineering rankings data through a multi-stage pipeline:

1. **Web Scraping** - Downloads HTML pages from NIRF rankings website
2. **Data Extraction** - Extracts institute IDs and metadata from HTML
3. **Image Download** - Downloads ranking visualization images for each institute
4. **OCR Processing** - Extracts detailed subcategory scores from images using PaddleOCR
5. **Data Consolidation** - Compiles results into Excel files

The system handles multiple years (2016-2025) and maintains separate processed data and failure logs.

## 🔄 Architecture & Workflow

```
Step 1: Html.py
├─ Downloads raw HTML from NIRF website
└─ Saves as nirf_engineering_{YEAR}_raw.html

Step 2: Ins_id.py
├─ Parses HTML files
├─ Extracts institute IDs, names, cities, states, overall scores, and ranks
└─ Saves institute data to {YEAR}_id.csv

Step 3: Image.py
├─ Reads institute IDs from {YEAR}_id.csv
├─ Downloads ranking images from NIRF CDN
└─ Saves images to {YEAR}/ directory

Step 4: Final.py or Final_2024.py
├─ Processes images using PaddleOCR
├─ Extracts 17 subcategory scores from each image
└─ Saves results to output/ directory
    ├─ {YEAR}.xlsx (successful extractions)
    └─ nirf_scores_failed_{YEAR}.xlsx (failed extractions with debug info)
```

## 📁 Project Structure

```
Marketing/
├── README.md                          # This file
├── Final.py                           # Main OCR extraction script (automated row detection)
├── Final_2024.py                      # Optimized version with fixed coordinates (for 2025 data)
├── Html.py                            # Downloads NIRF HTML ranking pages
├── Ins_id.py                          # Extracts institute IDs from HTML
├── Image.py                           # Downloads ranking images from NIRF CDN
├── nEW.py                             # Utility/experimental script
│
├── Data Files (CSV):
├── 2018_id.csv                        # Institute IDs for 2018
├── 2019_id.csv                        # Institute IDs for 2019
├── 2020_id.csv                        # Institute IDs for 2020
├── 2021_id.csv                        # Institute IDs for 2021
├── 2022_id.csv                        # Institute IDs for 2022
├── 2023_id.csv                        # Institute IDs for 2023
├── 2024_id.csv                        # Institute IDs for 2024
├── 2025_id.csv                        # Institute IDs for 2025
│
├── HTML Files (Raw Rankings):
├── nirf_engineering_2016_raw.html     # Raw HTML from 2016 rankings page
├── nirf_engineering_2017_raw.html     # Raw HTML from 2017 rankings page
├── nirf_engineering_2018_raw.html     # Raw HTML from 2018 rankings page
├── ... (through 2025)
│
├── Image Directories:
├── 2018/                              # Downloaded ranking images for 2018
├── 2019/                              # Downloaded ranking images for 2019
├── ... (through 2025)
├── nirf_images/                       # Alternative/additional images storage
│
└── output/                            # Final extracted data
    ├── 2018_new.xlsx                  # Successful extractions for 2018
    ├── nirf_scores_failed_2018.xlsx   # Failed extractions for 2018
    ├── 2019.xlsx                      # Successful extractions for 2019
    ├── ... (for all years)
    └── 2025.xlsx                      # Latest successful extractions for 2025
```

## 📜 Scripts Documentation

### 1. **Html.py** - Download NIRF Rankings HTML
**Purpose:** Fetches raw HTML pages from NIRF rankings website

**Configuration:**
- Year range: 2016-2025
- Category: Engineering Ranking
- Output: Raw HTML files

**Process:**
- Constructs URL: `https://www.nirfindia.org/Rankings/{year}/EngineeringRanking.html`
- Downloads complete HTML content
- Saves to `nirf_engineering_{YEAR}_raw.html`

**Usage:**
```bash
python Html.py
```

**Output:** `nirf_engineering_2016_raw.html` through `nirf_engineering_2025_raw.html`

---

### 2. **Ins_id.py** - Extract Institute Data from HTML
**Purpose:** Parses HTML files and extracts institute information

**Configuration:**
- Input: `nirf_engineering_{YEAR}_raw.html`
- Output: `{YEAR}_id.csv`

**Extracted Data:**
- Institute ID (unique identifier)
- Institute Name
- City
- State
- Overall Score
- Overall Rank

**Process:**
- Parses HTML using BeautifulSoup
- Locates table with ID `tbl_overall`
- Extracts all rows from table body
- Filters valid rows (must have 6+ columns)
- Saves to CSV format

**Usage:**
```bash
python Ins_id.py  # Run for specific year after modifying YEAR variable
```

**Output:** `{YEAR}_id.csv` with institute metadata

---

### 3. **Image.py** - Download Ranking Images
**Purpose:** Downloads ranking visualization images for each institute

**Configuration Variables:**
- `OUTPUT_DIR`: Directory to save images (e.g., "2025")
- `YEAR`: Year of rankings
- `CATEGORY`: "Engineering" (fixed)

**Process:**
- Reads institute IDs from `{YEAR}_id.csv`
- Constructs image URL: `https://www.nirfindia.org/nirfpdfcdn/{YEAR}/graph/Engineering/{inst_id}.jpg`
- Downloads each image with 10-second timeout
- Saves image as `{inst_id}.jpg` in output directory
- Logs failed downloads to `failed_images.csv`

**Usage:**
```bash
python Image.py
```

**Output:**
- Images saved to `{YEAR}/` directory
- Failed downloads logged in `failed_images.csv`

---

### 4. **Final.py** - Main OCR Score Extraction
**Purpose:** Extracts detailed 17 subcategory scores from ranking images using PaddleOCR

**Configuration Variables:**
- `INPUT_DIR`: Input images directory (e.g., "2023")
- `OUTPUT_DIR`: Output directory for results
- `SUCCESS_FILE`: Excel file for successful extractions
- `FAILED_FILE`: Excel file for failed extractions

**Process:**
1. Loads PaddleOCR model (English, without angle classification)
2. For each image:
   - Reads image with OpenCV
   - Crops bottom 45% of image (table area)
   - Runs OCR on cropped region
   - Extracts decimal numbers (regex pattern: `\d+\.\d{2}`)
   - Groups values by vertical position (rows)
   - Extracts TOP row (score row) from detected rows
   - Sorts scores horizontally (left to right)
   - Validates exactly 17 scores extracted
3. Saves results to Excel
   - Success file: Institute image name + 17 scores
   - Failed file: Institute image name + failure reason + debug scores

**Key Functions:**

- **`crop_table_area(img)`**: Crops bottom 45% of image
- **`extract_subcategory_scores(ocr_results)`**: Extracts and validates 17 scores
- **`process_image(image_path)`**: Main processing pipeline

**Usage:**
```bash
python Final.py
```

**Output:**
- `output/2023.xlsx` - Successful extractions
- `output/nirf_scores_failed_2023.xlsx` - Failed extractions with debug info

---

### 5. **Final_2024.py** - Optimized OCR with Fixed Coordinates
**Purpose:** Alternative implementation with hard-coded ROI coordinates for improved accuracy

**Key Differences from Final.py:**
- Uses fixed crop coordinates instead of automatically detecting rows
- Crops ONLY the score row based on pixel coordinates
- More precise for specific image layouts
- Coordinates: X_START=160, Y_START=403, X_END=1910, Y_END=433

**Configuration:**
- `INPUT_DIR`: "2025"
- `OUTPUT_DIR`: "output"
- Fixed score row coordinates (pre-determined)

**Usage:**
```bash
python Final_2024.py
```

**Best For:** Years with consistent image dimensions and layouts (2025 tested)

---

### 6. **nEW.py** - Experimental/Utility Script
A utility script for testing or alternative implementations. Check file for specific functionality.

---

## 📊 Metrics/Columns Explained

The 17 extracted subcategory scores represent different evaluation metrics in NIRF Engineering Rankings:

| Column | Full Name | Meaning |
|--------|-----------|---------|
| **SS** | Student Strength | Evaluation of student body quality and size |
| **FSR** | Faculty Student Ratio | Ratio of faculty members to students |
| **FQE** | Faculty with Quality Equivalent | Quality equivalent of faculty members (PhDs, publications) |
| **FRU** | Faculty Research Utilization | Proportion of faculty engaged in research |
| **PU** | Publications Unpublished | Research publications and output quality |
| **QP** | Quality of Publications | Citation impact and quality of published research |
| **IPR** | Intellectual Property Rights | Patents filed and granted |
| **FPPP** | Faculty Perception & PhD Participation | Faculty reputation and doctoral student participation |
| **GPH** | Graduation Pass Rate | Percentage of students who graduate on time |
| **GUE** | Graduate Employment | Employment rate of graduates |
| **MS** | Master's Score | Quality metrics for master's programs |
| **GPHD** | Graduate PhD | Percentage of graduates pursuing PhDs |
| **RD** | Research Infrastructure | Research facilities and equipment |
| **WD** | Wireless/Digital Infrastructure | Digital infrastructure and technology |
| **ESCS** | Examination & Student Class Strength | Exam performance and student cohort strength |
| **PCS** | Program Curriculum Strength | Quality and comprehensiveness of curriculum |
| **PR** | Program Reputation | Overall program reputation and recognition |

**Scale:** Typically 0-100 for each metric

---

## 🔧 Installation & Setup

### Prerequisites
- Python 3.7+
- pip (Python package manager)
- Internet connection (for downloading data)

### Step 1: Install Required Packages

```bash
pip install pandas openpyxl paddleocr opencv-python requests beautifulsoup4 numpy
```

### Package Details:
- **pandas** - Data manipulation and Excel export
- **openpyxl** - Excel file writing
- **paddleocr** - OCR engine for text extraction
- **opencv-python (cv2)** - Image processing
- **requests** - HTTP requests for downloading
- **beautifulsoup4** - HTML parsing
- **numpy** - Numerical operations

### Step 2: Verify Installation
```bash
python -c "import paddleocr; print('All packages installed successfully!')"
```

### Step 3: Initial Setup
Ensure you have:
- A `Marketing/` working directory
- Internet access for downloading data
- ~500MB-1GB free disk space (for images and models)

---

## 📖 Usage Guide

### Complete Pipeline (Year-by-Year)

**For Year 2025 (Example):**

#### 1. Download HTML Rankings
```bash
python Html.py
# Output: nirf_engineering_2025_raw.html
```

#### 2. Extract Institute IDs
Before running, edit `Ins_id.py` and set:
```python
def extract_nirf_with_image(html_path="nirf_engineering_2025_raw.html", year=2025):
```
Then run:
```bash
python Ins_id.py
# Output: 2025_id.csv
```

#### 3. Download Images
Edit `Image.py` and set:
```python
OUTPUT_DIR = "2025"
YEAR = "2025"
```
Then run:
```bash
python Image.py
# Output: Images in 2025/ directory, failed_images.csv for errors
```

#### 4. Extract Scores with OCR

**Option A - Automatic row detection (Final.py):**
```bash
# Edit Final.py, set INPUT_DIR = "2025"
python Final.py
# Output: output/2025.xlsx, output/nirf_scores_failed_2025.xlsx
```

**Option B - Fixed coordinates (Final_2024.py, for 2025):**
```bash
# Edit Final_2024.py if needed
python Final_2024.py
# Output: output/2025.xlsx, output/nirf_scores_failed_2025.xlsx
```

### Reprocessing Existing Data

If you need to reprocess images without re-downloading:
```bash
# Ensure images are in INPUT_DIR (e.g., 2025/)
python Final.py  # Or Final_2024.py
```

---

## 📤 Output Files

### Success Output: `output/2025.xlsx`
**Columns:**
- Institute_Image: Image filename (e.g., "ABCD001.jpg")
- SS, FSR, FQE, FRU, PU, QP, IPR, FPPP, GPH, GUE, MS, GPHD, RD, WD, ESCS, PCS, PR (17 score columns)

**Example Row:**
```
Institute_Image  | SS    | FSR   | FQE   | ... | PR
INST001.jpg      | 85.50 | 72.30 | 68.40 | ... | 79.20
```

### Failure Output: `output/nirf_scores_failed_2025.xlsx`
**Columns:**
- Institute_Image: Image filename
- Failure_Reason: Reason for failure (e.g., "Expected 17 scores, got 15")
- Extracted_Values_Debug: List of values that were extracted (for debugging)

**Example Row:**
```
Institute_Image  | Failure_Reason              | Extracted_Values_Debug
INST002.jpg      | Image not readable          | None
INST003.jpg      | Expected 17 scores, got 12  | [85.5, 72.3, 68.4, ..., 79.2]
```

---

## 📦 Requirements

### System Requirements
- **OS:** Windows, macOS, or Linux
- **RAM:** 4GB minimum (8GB recommended for faster OCR)
- **Disk Space:** 2-5GB per year processed (includes images and models)
- **Internet:** Required for downloading HTML and images

### Python Packages (See Installation)
```
pandas>=1.0.0
openpyxl>=2.6.0
paddleocr>=2.6.0
opencv-python>=4.5.0
requests>=2.20.0
beautifulsoup4>=4.9.0
numpy>=1.19.0
```

### NIRF Data Sources
- Website: https://www.nirfindia.org/
- Images CDN: https://www.nirfindia.org/nirfpdfcdn/
- Supported Years: 2016-2025

---

## 🐛 Troubleshooting

### Common Issues & Solutions

#### 1. **"ModuleNotFoundError: No module named 'paddleocr'"**
```bash
# Install missing package
pip install paddleocr
# If issues persist, try:
pip install --upgrade paddleocr
```

#### 2. **"Image not readable" or "cv2.imread returns None"**
- Verify image file is not corrupted
- Check file format (.jpg, .png, .jpeg)
- Ensure image path is correct
- Re-download image using Image.py

#### 3. **"Expected 17 scores, got X"**
- Image quality issues - re-download image
- Table layout changed - OCR detection failed
- Use `Final_2024.py` with fixed coordinates if available
- Check debug values in failed Excel file

#### 4. **Slow OCR Processing**
- PaddleOCR downloads model on first run (~100MB)
- Patience required for first execution
- Subsequent runs are faster (models cached)
- Use GPU acceleration if available (CUDA)

#### 5. **"Request timeout" when downloading images**
- Network connectivity issue
- NIRF server temporarily unavailable
- Increase timeout in Image.py: `timeout=20` (instead of 10)
- Retry manually or delete failed_images.csv and rerun

#### 6. **Excel file "Permission denied"**
- Close Excel file if open
- Ensure output/ directory exists
- Check write permissions on output/ folder

#### 7. **Missing columns in output (fewer than 17 scores)**
- Image resolution too low
- Table not fully visible in image
- Crops coordinates incorrect
- Verify INPUT_DIR points to correct image folder

#### 8. **Empty output files (no rows)**
- No images in INPUT_DIR
- All images processing failed
- Check failed xlsx file for reasons
- Verify directory path in configuration

### Debug Tips

1. **Check Image Quality:**
   ```bash
   # Open images in OUTPUT_DIR folder visually
   # Look for clear, readable score tables
   ```

2. **Test Single Image:**
   - Modify script to process one image
   - Review `Extracted_Values_Debug` in failed file

3. **Verify OCR Setup:**
   ```bash
   python -c "from paddleocr import PaddleOCR; ocr = PaddleOCR(); print('OCR ready')"
   ```

4. **Check Institute ID Extraction:**
   ```bash
   # Open 2025_id.csv
   # Verify institute IDs match expected format
   ```

---

## 📝 Notes & Guidelines

### For Production Use
1. **Schedule regular updates:** Set up automated runs for new ranking years
2. **Monitor failure logs:** Investigate high failure rates
3. **Backup data:** Keep historical Excel files
4. **Version control:** Track configuration changes

### Data Quality
- Score ranges typically 0-100
- Decimal format: XX.XX (two decimal places)
- Validate extracted range for outliers
- Cross-reference with manual samples

### Performance Optimization
- Process years in parallel (if available system resources)
- Use Final_2024.py for consistent layouts
- Pre-crop images if dimensions known
- Cache OCR models locally

### Future Enhancements
- Add support for other NIRF categories (Management, Law, etc.)
- Implement parallel image processing
- Add validations against known score ranges
- Create web dashboard for results

---

## 📧 Support & Contribution

For issues, improvements, or questions:
- Review troubleshooting section above
- Check console output for specific error messages
- Verify all configuration variables are set correctly
- Ensure all input files exist before running scripts

---

**Last Updated:** February 2026  
**Project Version:** 2.0  
**Status:** Active
