from bs4 import BeautifulSoup
import pandas as pd
import numpy as np

def extract_nirf_with_image(html_path, year):
    with open(html_path, "r", encoding="utf-8", errors="ignore") as f:
        soup = BeautifulSoup(f, "html.parser")

    table = soup.find("table", id="tbl_overall")
    rows = []
    institute_ids_list = [] # Initialize a list to store all institute IDs

    for tr in table.find("tbody").find_all("tr"):
        tds = tr.find_all("td")
        if len(tds) < 6:
            continue

        # 1⍡ Institute ID
        institute_id = tds[0].get_text(strip=True)
        institute_ids_list.append(institute_id) # Add institute ID to the list

        # 2⍡ Institute Name (only visible text)
        institute_name = tds[1].find(text=True, recursive=False).strip()

        # 3⍡ City, State, Score, Rank
        city  = tds[2].get_text(strip=True)
        state = tds[3].get_text(strip=True)
        score = tds[4].get_text(strip=True)
        rank  = tds[5].get_text(strip=True)

        # 4⍡ Sub-scores (from hidden table)
        tlr = rp = go = oi = pr = np.nan
        hidden = tds[1].find("div", class_="tbl_hidden")
        if hidden:
            vals = hidden.find_all("td")
            if len(vals) >= 5:
                tlr = vals[0].get_text(strip=True)
                rp  = vals[1].get_text(strip=True)   # RPC → RP
                go  = vals[2].get_text(strip=True)
                oi  = vals[3].get_text(strip=True)
                pr  = vals[4].get_text(strip=True)

        # 5⍡ Graph Image (Photo) Link
        image_link = None
        for a in tds[1].find_all("a", href=True):
            if "graph" in a["href"]:
                image_link = a["href"]
                break

        rows.append([
            year, rank, institute_id, institute_name,
            city, state, score,
            tlr, rp, go, oi, pr,
            image_link
        ])
    
    # Save the collected institute IDs to a CSV file
    ids_df = pd.DataFrame(institute_ids_list, columns=["Institute ID"])
    ids_df.to_csv("2025_id.csv", index=False)
    print("\u2713 Saved Institute IDs to '2025_id.csv'")

    return rows


data = extract_nirf_with_image(
    "nirf_engineering_2025_raw.html",
    2025
)

df = pd.DataFrame(
    data,
    columns=[
        "Year", "Rank", "Institute ID", "Institute Name",
        "City", "State", "Score",
        "TLR", "RP", "GO", "OI", "PR",
        "Graph Image Link"
    ]
)

df.head()