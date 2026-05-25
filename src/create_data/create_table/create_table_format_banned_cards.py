import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os

load_dotenv()

db_user = os.getenv("POSTGRES_USER")
db_password = os.getenv("POSTGRES_PASSWORD")
db_host = os.getenv("POSTGRES_HOST")
db_name = os.getenv("POSTGRES_DATABASE")

engine = create_engine(f'postgresql+psycopg2://{db_user}:{db_password}@{db_host}/{db_name}')

format_banned_cards = [
    (2, 100),
    (2, 50),
    (3, 1000),
]

with engine.begin() as conn:
    for id_format, id_card in format_banned_cards:

        conn.execute(
            text("""
                INSERT INTO format_banned_cards (id_format, id_card)
                VALUES (:id_format, :id_card)
            """),
            {
                "id_format": id_format,
                "id_card": id_card
            }
        )

print("✅ Banned_cards inserted into formats_banned_cards.")
