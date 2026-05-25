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

csv_file = "data/Supertypes.csv"
table_name = "card_supertypes"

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
        except:
            print(f"⚠️ Invalid list for the card {id_card_magic} : {raw_list}")
            continue

        if not isinstance(supertypes, list) or len(supertypes) == 0:
            continue

        for supertype_name in supertypes:
            res = conn.execute(
                text("""
                    SELECT id_supertype
                    FROM supertypes
                    WHERE supertype_name = :name
                """),
                {"name": supertype_name}
            ).fetchone()

            if res is None:
                print(f"⚠️ unknown supertype : '{supertype_name}' → ignored")
                continue

            id_supertype = res[0]

            conn.execute(
                text("""
                    INSERT INTO card_supertypes (id_card_magic, id_supertype)
                    VALUES (:id_card_magic, :id_supertype)
                    ON CONFLICT DO NOTHING
                """),
                {"id_card_magic": id_card_magic, "id_supertype": id_supertype}
            )

print("✅ Import finished: card_supertypes populated correctly.")
