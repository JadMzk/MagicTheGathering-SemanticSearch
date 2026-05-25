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

formats = [
    ("format_default_1", 1, 20, 5),
    ("format_default_2", 5, 50, 10),
    ("format_default_3", 2, 100, 100),
]

with engine.begin() as conn:
    for format_name, min_size, max_size, max_copies in formats:

        conn.execute(
            text("""
                INSERT INTO decks_formats (format_name, min_size, max_size, max_copies)
                VALUES (:format_name, :min_size, :max_size, :max_copies)
                ON CONFLICT (format_name) DO NOTHING
            """),
            {
                "format_name": format_name,
                "min_size": min_size,
                "max_size": max_size,
                "max_copies": max_copies
            }
        )

print("✅ Formats inserted into decks_formats.")
