import json
import csv

# ---------- CONFIGURATION ----------
JSON_FILE = "data/bdd_images.json"
CSV_FILE = "data/Images.csv"
# -----------------------------------

with open(JSON_FILE, "r", encoding="utf-8") as f:
    cards = json.load(f)

rows = []

for card in cards:
    oracle_id = card.get("oracle_id")
    normal_image = None

    if "image_uris" in card and "normal" in card["image_uris"]:
        normal_image = card["image_uris"]["normal"]

    if oracle_id and normal_image:
        rows.append([oracle_id, normal_image])

with open(CSV_FILE, "w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f, delimiter="|")
    writer.writerow(["oracle_id", "image_normal"])
    writer.writerows(rows)

print(f"✅ Export successful: {len(rows)} cards written to {CSV_FILE}")
