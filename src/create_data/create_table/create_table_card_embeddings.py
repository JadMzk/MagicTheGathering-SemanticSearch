import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os
import ast

load_dotenv()

db_user = os.getenv("POSTGRES_USER")
db_password = os.getenv("POSTGRES_PASSWORD")
db_host = os.getenv("POSTGRES_HOST")
db_name = os.getenv("POSTGRES_DATABASE")

csv_file_1 = "data/Embeddings_description.csv"
csv_file_2 = "data/Embeddings_general.csv"
table_name = "card_embeddings"

df1 = pd.read_csv(csv_file_1, sep='\t', quotechar='"', on_bad_lines='skip', engine='python')
df2 = pd.read_csv(csv_file_2, sep='\t', quotechar='"', on_bad_lines='skip', engine='python')

df = pd.concat([df1, df2], ignore_index=True)


def to_pgvector(x, dim=1024):
    try:
        if isinstance(x, str):
            x = ast.literal_eval(x.replace('{', '[').replace('}', ']'))

        if isinstance(x, list):
            if len(x) == 0:
                x = [0.0] * dim

            return "[" + ",".join(map(str, x)) + "]"

    except Exception:
        return "[" + ",".join(["0.0"] * dim) + "]"


df['vector'] = df['vector'].apply(to_pgvector)

engine = create_engine(f'postgresql+psycopg2://{db_user}:{db_password}@{db_host}/{db_name}')

df.to_sql(
    table_name,
    engine,
    if_exists='append',
    index=False
)

print(f"✅ Import complete: {len(df)} rows inserted!")
