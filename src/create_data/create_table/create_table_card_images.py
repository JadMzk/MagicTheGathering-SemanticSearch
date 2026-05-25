from sqlalchemy import create_engine, text
import pandas as pd
from dotenv import load_dotenv
import os

load_dotenv()

db_user = os.getenv("POSTGRES_USER")
db_password = os.getenv("POSTGRES_PASSWORD")
db_host = os.getenv("POSTGRES_HOST")
db_name = os.getenv("POSTGRES_DATABASE")

csv_file = "data/Images.csv"
table_name = "card_images"

df = pd.read_csv(csv_file, sep='|', engine='python')

engine = create_engine(f'postgresql+psycopg2://{db_user}:{db_password}@{db_host}/{db_name}')

df.to_sql(table_name, engine, if_exists='append', index=False)

with engine.begin() as conn:
    conn.execute(text("""
        ALTER TABLE card_images
        RENAME COLUMN oracle_id TO id_card_magic;
    """))
    conn.execute(text("""
        ALTER TABLE card_images
        RENAME COLUMN image_normal TO url_image;
    """))

print(f"✅ The CSV was successfully imported and columns were renamed in '{table_name}'!")
