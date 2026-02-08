import requests
import pandas as pd
import os

# ================= CONFIG ================= #

OUTPUT_DIR = "2025"
FAILED_FILE = "failed_images.csv"

YEAR = "2025"
CATEGORY = "Engineering"

# ========================================= #

# Load institute IDs
df = pd.read_csv("2025_id.csv")

os.makedirs(OUTPUT_DIR, exist_ok=True)

failed_ids = []

for inst_id in df["Institute ID"]:
    print(f"🔽 Downloading {inst_id}...")

    url = f"https://www.nirfindia.org/nirfpdfcdn/{YEAR}/graph/Engineering/{inst_id}.jpg"
    save_path = os.path.join(OUTPUT_DIR, f"{inst_id}.jpg")

    try:
        response = requests.get(url, timeout=10)

        if response.status_code != 200:
            print(f"❌ Image not found for {inst_id}")
            failed_ids.append(inst_id)
            continue

        with open(save_path, "wb") as f:
            f.write(response.content)

        print(f"✅ Saved {save_path}")

    except Exception as e:
        print(f"🔥 Error downloading {inst_id}: {e}")
        failed_ids.append(inst_id)

# -------- Save Failed IDs -------- #

if failed_ids:
    pd.DataFrame(failed_ids, columns=["Institute ID"]).to_csv(
        FAILED_FILE, index=False
    )
    print(f"\n⚠️ Failed IDs saved → {FAILED_FILE}")

print("\n🎉 Download complete")
print(f"Total attempted: {len(df)}")
print(f"Successful: {len(df) - len(failed_ids)}")
print(f"Failed: {len(failed_ids)}")
