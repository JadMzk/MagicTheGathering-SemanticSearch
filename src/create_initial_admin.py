import getpass
import logging
from typing import Optional
import bcrypt
import sys
from pathlib import Path

# file path : .../Projet_info_2A/src/utils/create_initial_admin.py
CURRENT_FILE = Path(__file__).resolve()
UTILS_DIR = CURRENT_FILE.parent          # src/utils
SRC_DIR = UTILS_DIR.parent               # src
PROJECT_ROOT = SRC_DIR.parent            # Projet_info_2A

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

try:
    from src.dao.db_connection import DBConnection
    from src.dao.registered_user_dao import RegisteredUserDAO
    from src.business_object.registered_user import RegisteredUser
    from src.business_object.admin import Admin
except ImportError as e:
    print(f"Application module import error: {e}")
    print("Please ensure the script is run from the project root directory.")
    exit(1)

logging.basicConfig(level=logging.INFO)

# ====================================================================
# BCRYPT HASHING FUNCTION
# ====================================================================


def hash_password(password: str) -> str:
    """
    Hashes the plain-text password using bcrypt.
    This must exactly match the hashing logic in your service layer.
    """

    salt = bcrypt.gensalt()

    hashed_password_bytes = bcrypt.hashpw(password.encode('utf-8'), salt)

    return hashed_password_bytes.decode('utf-8')


def create_admin_user():
    """
    Main function to insert an initial Admin/Player user directly into the database.
    """
    logging.info("--- Initial User Creation Tool (Admin/Player) ---")

    try:
        db_conn = DBConnection()
        registered_user_dao = RegisteredUserDAO(db_conn)

    except Exception as e:
        logging.error(f"Database initialization error: {e}")
        return

    while True:
        username = input("Enter the username: ").strip()
        if not username:
            logging.error("Username cannot be empty.")
            continue

        try:
            existing_user: Optional[RegisteredUser] = (
                        registered_user_dao.get_registereduser_by_username(username))
            if existing_user:
                logging.error(f"Error: User '{username}' already "
                              f"exists (ID: {existing_user.id_user}).")
                continue
            break
        except Exception as e:
            logging.error(f"Database verification error: {e}")
            return

    while True:
        password = getpass.getpass("Enter the password: ").strip()
        password_confirm = getpass.getpass("Confirm the password: ").strip()

        if not password:
            logging.error("Password cannot be empty.")
            continue

        if password != password_confirm:
            logging.error("Passwords do not match. Please try again.")
            continue

        break

    hashed_pwd = hash_password(password)
    try:
        new_user = Admin(
            id_user=None,
            username=username,
            hashed_password=hashed_pwd
        )

        inserted_id = (
            registered_user_dao.insert_user(
                new_user.username,
                new_user.role,
                new_user.hashed_password)
                )

        if inserted_id:
            logging.info("\n--- SUCCESS ---")
            logging.info("Admin user created successfully.")
            logging.info(f"User ID (DB): {inserted_id}")
            logging.info(f"Username: {username}")
            logging.info(f"Role: {new_user.role}")
            logging.info("The BCRYPT HASHED password has been inserted into the database.")
            logging.info("-------------------\n")
        else:
            logging.error("Database insertion failed. (DAO.insert did not return an ID)")

    except Exception as e:
        logging.error(f"Fatal error during user insertion: {e}")


if __name__ == "__main__":
    create_admin_user()
