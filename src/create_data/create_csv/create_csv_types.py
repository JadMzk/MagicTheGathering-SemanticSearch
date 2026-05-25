import json
import csv

# ---------- CONFIGURATION ----------
JSON_FILE = "data/AtomicCards.json"
CSV_FILE = "data/Types.csv"
# -----------------------------------

with open(JSON_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

carte = data["data"]

info_carte = list(carte.items())

list_info = []

for card_name, info in info_carte:
    types = ""
    id_card_magic = ""
    dic_carte = info[0]
    if "types" in dic_carte:
        types = dic_carte["types"]
    if "identifiers" in dic_carte:
        id_card_magic = dic_carte["identifiers"]["scryfallOracleId"]
    list_info.append((types, id_card_magic))

with open(CSV_FILE, "w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f, delimiter="\t")
    writer.writerow(["types", "id_card_magic"])
    for types, id_card_magic in list_info:
        writer.writerow([types, id_card_magic])

print(f"✅ Embeddings exported to {CSV_FILE}")
