import json
import csv


# ---------- CONFIGURATION ----------
JSON_FILE = "data/AtomicCards.json"
CSV_FILE = "data/Cards.csv"
# -----------------------------------

with open(JSON_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

carte = data["data"]

info_carte = list(carte.items())

list_info = []

for card_name, info in info_carte:
    text = ""
    mana_cost = ""
    mana_value = ""
    types = ""
    supertypes = ""
    subtypes = ""
    power = ""
    toughness = ""
    dic_carte = info[0]
    id_card_magic = ""
    if "text" in dic_carte:
        text = dic_carte["text"]
    if "manaCost" in dic_carte:
        mana_cost = dic_carte["manaCost"]
    if "manaValue" in dic_carte:
        mana_value = dic_carte["manaValue"]
    if "power" in dic_carte:
        power = dic_carte["power"]
    if "toughness" in dic_carte:
        toughness = dic_carte["toughness"]
    if "identifiers" in dic_carte:
        id_card_magic = dic_carte["identifiers"]["scryfallOracleId"]
    list_info.append((card_name, text, mana_cost, mana_value, power, toughness, id_card_magic))

with open(CSV_FILE, "w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f, delimiter="\t")
    writer.writerow(["card_name", "text", "mana_cost", "mana_value", "power", "toughness", "id_card_magic"])
    for card_name, text, mana_cost, mana_value, power, toughness, id_card_magic in list_info:
        writer.writerow([card_name, text, mana_cost, mana_value, power, toughness, id_card_magic])

print(f"✅ Embeddings exported to {CSV_FILE}")

"""
if "types" in dic_carte:
        types = dic_carte["types"]
    if "supertypes" in dic_carte:
        supertypes = dic_carte["supertypes"]
    if "subtypes" in dic_carte:
        subtypes = dic_carte["subtypes"]"""
