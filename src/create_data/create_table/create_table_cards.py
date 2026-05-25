import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os

load_dotenv()

db_user = os.getenv("POSTGRES_USER")
db_password = os.getenv("POSTGRES_PASSWORD")
db_host = os.getenv("POSTGRES_HOST")
db_name = os.getenv("POSTGRES_DATABASE")

csv_file = "data/Cards.csv"
table_name = "cards"

df = pd.read_csv(csv_file, sep='\t', quotechar='"', on_bad_lines='skip', engine='python')

if 'id_card' in df.columns:
    df = df.drop(columns=['id_card'])

engine = create_engine(f'postgresql+psycopg2://{db_user}:{db_password}@{db_host}/{db_name}')

df.to_sql(table_name, engine, if_exists='append', index=False)

print(f"The CSV was successfully imported into the PostgreSQL table '{table_name}'!")
