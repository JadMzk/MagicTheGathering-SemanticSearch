import json
import src.utility
import csv

# ---------- CONFIGURATION ----------
JSON_FILE = "data/AtomicCards.json"
CSV_FILE = "data/Embeddings_description.csv"
BATCH_SIZE = 64
# -----------------------------------

with open(JSON_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

carte = data["data"]

info_carte = list(carte.items())

list_info_desc = []

for card_name, info in info_carte:
    text = ""
    dic_carte = info[0]
    if "text" in dic_carte:
        text = dic_carte["text"]
    list_info_desc.append((card_name, text))

with open(CSV_FILE, "w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f, delimiter="\t")
    writer.writerow(["card_name", "embedding_type", "vector"])
    for card_name, text in list_info_desc:
        try:
            if not text:
                vector = []
            else:
                vector = src.utility.embedding(text)
            embedding_type = "description"
            writer.writerow((card_name, embedding_type, vector))
        except Exception as e:
            print(f"⚠️ Erron on {card_name}: {e}")
            writer.writerow((card_name, "general", f"ERROR: {e}"))
            continue

print(f"✅ Embeddings exported to {CSV_FILE}")
