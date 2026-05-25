import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os
import ast

SCHEMA = "mtg_test"

load_dotenv()

db_user = os.getenv("POSTGRES_USER")
db_password = os.getenv("POSTGRES_PASSWORD")
db_host = os.getenv("POSTGRES_HOST")
db_name = os.getenv("POSTGRES_DATABASE")

csv_file = "data/Types.csv"
table_name = "types"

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
        except Exception:
            print(f"⚠️ Invalid list for the card {id_card_magic} : {raw_list}")
            continue

        if not isinstance(types, list) or len(types) == 0:
            continue

        for type_name in types:
            conn.execute(
                text(f"""
                    INSERT INTO {SCHEMA}.{table_name} (type_name)
                    VALUES (:type_name)
                    ON CONFLICT (type_name) DO NOTHING
                """),
                {"type_name": type_name}
            )

print("✅ Import finished: types populated correctly.")
