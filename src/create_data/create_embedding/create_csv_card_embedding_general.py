import json
import src.utility
import csv
import time

# ---------- CONFIGURATION ----------
JSON_FILE = "data/AtomicCards.json"
CSV_FILE = "data/Embeddings_general.csv"
BATCH_SIZE = 64
# -----------------------------------

with open(JSON_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

carte = data["data"]

info_carte = list(carte.items())

list_info_gen = []

for card_name, info in info_carte:
    text = ""
    mana_cost = ""
    mana_value = ""
    type_line = ""
    supertypes = ""
    subtypes = ""
    keywords = ""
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
    if "type" in dic_carte:
        type_line = dic_carte["type"]
    if "supertypes" in dic_carte:
        supertypes = dic_carte["supertypes"]
    if "subtypes" in dic_carte:
        subtypes = dic_carte["subtypes"]
    if "keywords" in dic_carte:
        keywords = dic_carte["keywords"]
    if "power" in dic_carte:
        power = dic_carte["power"]
    if "toughness" in dic_carte:
        toughness = dic_carte["toughness"]
    if "identifiers" in dic_carte:
        id_card_magic = dic_carte["identifiers"]["scryfallOracleId"]
    list_info_gen.append((card_name, text, mana_cost, mana_value, type_line, supertypes, subtypes,
                          keywords, power, toughness, id_card_magic))

with open(CSV_FILE, "w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f, delimiter="\t")
    writer.writerow(["card_name", "embedding_type", "vector"])

    for i in range(0, len(list_info_gen), BATCH_SIZE):
        batch = list_info_gen[i:i + BATCH_SIZE]
        print(f"🧠 Traitement du batch {i // BATCH_SIZE + 1}/{len(list_info_gen) // BATCH_SIZE + 1}")

        for card_name, text, mana_cost, mana_value, type_line, supertypes, subtypes, keywords, power, toughness, id_card_magic in batch:
            query = (
                f"The name of the card is {card_name}. "
                f"The mana cost of the card is {mana_cost}. "
                f"The mana value of the card is {mana_value}. "
                f"The types of the card are {type_line}. "
                f"The supertypes of the card are {supertypes}. "
                f"The subtypes of the card are {subtypes}. "
                f"The keywords of the card are {keywords}. "
                f"The description of the card is {text}. "
                f"The power of the card is {power}. "
                f"The toughness of the card is {toughness}. "
                f"The id_card_magic of the card is {id_card_magic}."
            )

            try:
                vector = src.utility.embedding(query)
                writer.writerow((card_name, "general", vector))
            except Exception as e:
                print(f"⚠️ Error on {card_name}: {e}")
                writer.writerow((card_name, "general", f"ERROR: {e}"))
                continue

            time.sleep(0.2)

print(f"✅ Embeddings exported to {CSV_FILE}")
