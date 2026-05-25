import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os
import ast


load_dotenv()

db_user = os.getenv("POSTGRES_USER")
db_password = os.getenv("POSTGRES_PASSWORD")
db_host = os.getenv("POSTGRES_HOST")
db_name = os.getenv("POSTGRES_DATABASE")

csv_file = "data/Subtypes.csv"
table_name = "card_subtypes"

df = pd.read_csv(csv_file, sep='\t', quotechar='"', on_bad_lines='skip', engine='python')

engine = create_engine(f'postgresql+psycopg2://{db_user}:{db_password}@{db_host}/{db_name}')

with engine.begin() as conn:
    for _, row in df.iterrows():

        id_card_magic = row["id_card_magic"]
        raw_list = row["subtypes"]

        if pd.isna(raw_list) or raw_list.strip() == "":
            continue

        try:
            subtypes = ast.literal_eval(raw_list)
        except:
            print(f"⚠️ Invalid list for the card {id_card_magic} : {raw_list}")
            continue

        if not isinstance(subtypes, list) or len(subtypes) == 0:
            continue

        for subtype_name in subtypes:

            res = conn.execute(
                text("""
                    SELECT id_subtype
                    FROM subtypes
                    WHERE subtype_name = :name
                """),
                {"name": subtype_name}
            ).fetchone()

            if res is None:
                print(f"⚠️ subtype inconnu : '{subtype_name}' → ignoré")
                continue

            id_subtype = res[0]

            conn.execute(
                text("""
                    INSERT INTO card_subtypes (id_card_magic, id_subtype)
                    VALUES (:id_card_magic, :id_subtype)
                    ON CONFLICT DO NOTHING
                """),
                {"id_card_magic": id_card_magic, "id_subtype": id_subtype}
            )

print("✅ Import finished: card_subtypes populated correctly.")
