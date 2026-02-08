import requests

for year in range(2016, 2025):
    url = f"https://www.nirfindia.org/Rankings/{year}/EngineeringRanking.html"

    print(f"Downloading HTML content for year {year}...")
    response = requests.get(url)
        # Save raw HTML exactly as it appears on the website to a text file
    with open(f"nirf_engineering_{year}_raw.html", "w", encoding="utf-8") as file:
            file.write(response.text)

    print(f"✓ Saved complete HTML content to 'nirf_engineering_{year}_raw.html'")
    print(f"File size: {len(response.text):,} characters")
    print(f"\nThis file contains the exact HTML source code from the NIRF {year} rankings page.")
