import json
import csv

# ---------- CONFIGURATION ----------
JSON_FILE = "data/AtomicCards.json"
CSV_FILE = "data/Supertypes.csv"
# -----------------------------------

with open(JSON_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

carte = data["data"]

info_carte = list(carte.items())

list_info = []

for card_name, info in info_carte:
    supertypes = ""
    id_card_magic = ""
    dic_carte = info[0]
    if "supertypes" in dic_carte:
        supertypes = dic_carte["supertypes"]
    if "identifiers" in dic_carte:
        id_card_magic = dic_carte["identifiers"]["scryfallOracleId"]
    list_info.append((supertypes, id_card_magic))

with open(CSV_FILE, "w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f, delimiter="\t")
    writer.writerow(["supertypes", "id_card_magic"])
    for supertypes, id_card_magic in list_info:
        writer.writerow([supertypes, id_card_magic])

print(f"✅ Embeddings expoted to {CSV_FILE}")
