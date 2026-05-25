from typing import List, Optional
from src.dao.db_connection import DBConnection
from psycopg2.extras import RealDictCursor
from src.utils.singleton import Singleton
from src.business_object.registered_user import RegisteredUser
from src.business_object.admin import Admin
from src.business_object.player import Player

import logging


class RegisteredUserDAO(metaclass=Singleton):
    """
    Communicate with the user table.
    """
    def __init__(self, db_connector: DBConnection):
        """
        Initialize the RegisteredUserDAO with a database connection.

        Parameters
        ----------
        db_connector : DBConnection
            The database connection instance.
        """
        self.db_connector = db_connector

    def _build_registered_user(self, data: dict) -> RegisteredUser:
        """
        Factory method to build the appropriate user instance based on role.

        Parameters
        ----------
        data : dict
            Dictionary containing user data from the database.

        Returns
        -------
        RegisteredUser | Player | Admin
            The appropriate user instance based on the role in the database.
        """
        role = data.get('role', '').lower()
        id_user = data['id_user']
        username = data['user_name']
        hashed_password = data['hashed_password']

        if role == 'admin':
            return Admin(id_user, username, hashed_password)
        elif role == 'player':
            return Player(id_user, username, hashed_password)
        else:
            return RegisteredUser(id_user, username, hashed_password, role=data['role'])

    def get_role(self, id_user: int) -> Optional[str]:
        """
        Get the user's role.

        Parameters
        ----------
        id_user : int
            The user's identifier.

        Returns
        -------
        str or None
            The user's role if found, otherwise None.
        """
        try:
            connection = self.db_connector.connection
            with connection.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    """
                    SELECT role
                    FROM users u
                    WHERE u.id_user = %(id_user)s;
                    """,
                    {"id_user": id_user},
                )
                res = cursor.fetchone()
                return res["role"] if res else None
        except Exception as e:
            logging.error(f"Failed to get role for user ID {id_user}: {e}", exc_info=True)
            return None

    def get_registereduser_by_id(self, id_user: int) -> Optional[RegisteredUser]:
        """
        Retrieve a registered user by their ID.

        Parameters
        ----------
        id_user : int
            The user's identifier.

        Returns
        -------
        RegisteredUser or None
            The RegisteredUser object if found, otherwise None.
        """
        try:
            connection = self.db_connector.connection
            with connection.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    """
                    SELECT id_user, user_name, role, hashed_password
                    FROM users
                    WHERE id_user = %(id_user)s;
                    """,
                    {"id_user": id_user},
                )
                res = cursor.fetchone()
                return self._build_registered_user(res) if res else None
        except Exception as e:
            logging.error(f"Failed to retrieve user by ID {id_user}: {e}", exc_info=True)
            return None

    def get_registereduser_by_username(self, username: str) -> Optional[RegisteredUser]:
        """
        Retrieve a registered user by their username (optimized for login).

        Parameters
        ----------
        username : str
            The user's username.

        Returns
        -------
        RegisteredUser or None
            The RegisteredUser object if found, otherwise None.
        """
        try:
            connection = self.db_connector.connection
            with connection.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    """
                    SELECT id_user, user_name, role, hashed_password
                    FROM users
                    WHERE user_name = %(username)s
                    """,
                    {"username": username}
                )
                user_data = cursor.fetchone()
                return self._build_registered_user(user_data) if user_data else None
        except Exception as e:
            logging.error(f"Failed to retrieve user by username '{username}': {e}", exc_info=True)
            return None

    def list_users(self) -> Optional[List[RegisteredUser]]:
        """
        List all registered users.

        Returns
        -------
        list[RegisteredUser] or None
            A list of all RegisteredUser objects if any exist, otherwise None.
        """
        try:
            connection = self.db_connector.connection
            with connection.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    """
                    SELECT id_user, user_name, role, hashed_password
                    FROM users;
                    """
                )
                res = cursor.fetchall()
                return [self._build_registered_user(row) for row in res] if res else None
        except Exception as e:
            logging.error(f"Failed to list all users: {e}", exc_info=True)
            return None

    def insert_user(self, username: str, role: str, hashed_password: str) -> RegisteredUser:
        """
        Insert a new user (Sign Up) into the database.

        Parameters
        ----------
        username : str
            The user's username.
        role : str
            The user's role (e.g., 'player', 'admin').
        hashed_password : str
            The user's hashed password.

        Returns
        -------
        RegisteredUser
            The created RegisteredUser object with the new id_user.
        """
        connection = self.db_connector.connection
        try:
            with connection.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    """
                    INSERT INTO users (hashed_password, user_name, role)
                    VALUES (%(hashed_password)s, %(user_name)s, %(role)s)
                    RETURNING id_user, user_name, role, hashed_password;
                    """,
                    {
                        "hashed_password": hashed_password,
                        "user_name": username,
                        "role": role
                    },
                )
                new_user_data = cursor.fetchone()

                if not new_user_data:
                    raise Exception("Failed to retrieve new user data after insert.")

                connection.commit()
                return self._build_registered_user(new_user_data)

        except Exception:
            connection.rollback()
            raise

    def delete_user(self, id_user: int):
        """
        Delete an user from the users table.

        Parameters
        ----------
        id_user : int
            The user's identifier.

        Returns
        -------
        None
        """
        connection = self.db_connector.connection
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    DELETE FROM users
                    WHERE id_user = %(id_user)s;
                    """,
                    {"id_user": id_user},
                )
            connection.commit()
        except Exception:
            connection.rollback()
            raise

    def update_password(self, id_user: int, hashed_password: str):
        """
        Update the user's hashed password.

        Parameters
        ----------
        id_user : int
            The user's identifier.
        hashed_password : str
            The new hashed password.

        Returns
        -------
        None
        """
        connection = self.db_connector.connection
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE users
                    SET hashed_password = %(hashed_password)s
                    WHERE id_user = %(id_user)s;
                    """,
                    {
                        "hashed_password": hashed_password,
                        "id_user": id_user
                    },
                )
            connection.commit()
        except Exception:
            connection.rollback()
            raise
