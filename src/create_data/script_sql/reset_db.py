import os
from dotenv import load_dotenv
import psycopg2

load_dotenv()

# Database configuration
DB_CONFIG = {
    "dbname": os.getenv("POSTGRES_DATABASE"),
    "user": os.getenv("POSTGRES_USER"),
    "password": os.getenv("POSTGRES_PASSWORD"),
    "host": os.getenv("POSTGRES_HOST"),
    "port": os.getenv("POSTGRES_PORT")
}


# Initialisation
def init_database(file_path):
    try:
        script = open(file_path, encoding='utf-8')
        query = script.read()
        with psycopg2.connect(**DB_CONFIG) as connection:
            connection.autocommit = True
            with connection.cursor() as cursor:
                print("Connection established with the database.")
                cursor.execute(query)
                if 'test' in file_path:
                    print("Schema 'mtg_test' and tables created successfully.")
                else:
                    print("Tables created successfully in the public schema.")
    except Exception as e:
        print("Error while creating the schema", e)


# Execution
if __name__ == "__main__":
    init_database("src/create_data/script_sql/init_db.sql")
    init_database("src/create_data/script_sql/init_db_test.sql")
