import subprocess
import os

files_to_run = [
    "src/create_data/script_sql/reset_db.py",
    "src/create_data/create_csv/create_csv_card.py",
    "src/create_data/create_csv/create_csv_image.py",
    "src/create_data/create_csv/create_csv_subtypes.py",
    "src/create_data/create_csv/create_csv_supertypes.py",
    "src/create_data/create_csv/create_csv_types.py",
    "src/create_data/create_table/create_table_card_embeddings.py",
    "src/create_data/create_table/create_table_cards.py",
    "src/create_data/create_table/create_table_subtypes.py",
    "src/create_data/create_table/create_table_supertypes.py",
    "src/create_data/create_table/create_table_types.py",
    "src/create_data/create_table/create_table_card_images.py",
    "src/create_data/create_table/create_table_card_subtypes.py",
    "src/create_data/create_table/create_table_card_supertypes.py",
    "src/create_data/create_table/create_table_card_types.py",
    "src/create_data/create_table/create_table_decks_formats.py",
    "src/create_data/create_table/create_table_format_banned_cards.py",
    "src/create_data/create_table/create_table_test_types.py",
    "src/create_data/create_table/create_table_test_supertypes.py",
    "src/create_data/create_table/create_table_test_subtypes.py"
]

for file_path in files_to_run:
    if os.path.exists(file_path):
        print(f"➡️ Execution of {file_path}")
        subprocess.run(["python", file_path])
    else:
        print(f"⚠️ File not found : {file_path}")
