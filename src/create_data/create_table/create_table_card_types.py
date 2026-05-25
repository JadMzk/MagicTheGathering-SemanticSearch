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

csv_file = "data/Types.csv"
table_name = "card_types"

df = pd.read_csv(csv_file, sep='\t', quotechar='"', on_bad_lines='skip', engine='python')

engine = create_engine(f'postgresql+psycopg2://{db_user}:{db_password}@{db_host}/{db_name}')

with engine.begin() as conn:
    for _, row in df.iterrows():

        id_card_magic = row["id_card_magic"]
        raw_list = row["types"]

        if pd.isna(raw_list) or raw_list.strip() == "":
            continue

        try:
            types = ast.literal_eval(raw_list)
        except:
            print(f"⚠️ Liste invalide pour la carte {id_card_magic} : {raw_list}")
            continue

        if not isinstance(types, list) or len(types) == 0:
            continue

        for type_name in types:

            res = conn.execute(
                text("""
                    SELECT id_type
                    FROM types
                    WHERE type_name = :name
                """),
                {"name": type_name}
            ).fetchone()

            if res is None:
                print(f"⚠️ unknown type : '{type_name}' → ignored")
                continue

            id_type = res[0]

            conn.execute(
                text("""
                    INSERT INTO card_types (id_card_magic, id_type)
                    VALUES (:id_card_magic, :id_type)
                    ON CONFLICT DO NOTHING
                """),
                {"id_card_magic": id_card_magic, "id_type": id_type}
            )

print("✅ Import finished: card_types populated correctly.")
