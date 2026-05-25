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

csv_file = "data/Supertypes.csv"
table_name = "supertypes"

df = pd.read_csv(csv_file, sep='\t', quotechar='"', on_bad_lines='skip', engine='python')

engine = create_engine(f'postgresql+psycopg2://{db_user}:{db_password}@{db_host}/{db_name}')

with engine.begin() as conn:
    for _, row in df.iterrows():

        id_card_magic = row["id_card_magic"]
        raw_list = row["supertypes"]

        if pd.isna(raw_list) or raw_list.strip() == "":
            continue

        try:
            supertypes = ast.literal_eval(raw_list)
        except Exception:
            print(f"⚠️ Invalid list for the card {id_card_magic} : {raw_list}")
            continue

        if not isinstance(supertypes, list) or len(supertypes) == 0:
            continue

        for supertype_name in supertypes:
            conn.execute(
                text(f"""
                    INSERT INTO {SCHEMA}.{table_name} (supertype_name)
                    VALUES (:supertype_name)
                    ON CONFLICT (supertype_name) DO NOTHING
                """),
                {"supertype_name": supertype_name}
            )
print("✅ Import finished: supertypes populated correctly.")
