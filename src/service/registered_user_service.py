from typing import Optional, List
from src.dao.registered_user_dao import RegisteredUserDAO
from src.business_object.registered_user import RegisteredUser
import bcrypt
import logging
import uuid


class RegisteredUserService:
    """
    Service class for handling business logic related to registered users,
    including password management (hashing) and authentication.

    Parameters
    ----------
    dao : RegisteredUserDAO
        Data access object for registered user operations.
    """

    def __init__(self, dao: RegisteredUserDAO):
        self.dao = dao
        self.sessions: dict[str, int] = {}

    def sign_up(self, username: str, password: str) -> RegisteredUser:
        """
        Register a new player account (public method).

        Parameters
        ----------
        username : str
            The desired username.
        password : str
            The user's password (will be hashed).

        Returns
        -------
        RegisteredUser
            The newly created user object.
        """
        if not isinstance(username, str) or not isinstance(password, str):
            raise TypeError("Username and password must be strings.")

        if not username or not password:
            raise ValueError("Username and password cannot be empty.")

        # Only "Player" role allowed for public sign-up
        role = "Player"

        # Check if username already exists
        existing_user = self.get_user_by_username(username)
        if existing_user:
            raise ValueError(f"Username '{username}' is already taken.")
        return self.insert_user(username=username, password=password, role=role)

    def insert_user(self, username: str, password: str, role: str) -> RegisteredUser:
        """
        Creates and inserts a new registered user, ensuring the password is
        hashed using bcrypt before persistence.

        Parameters
        ----------
        username : str
            The unique username for the new account.
        password : str
            The plain text password.
        role : str
            The user's role (e.g., 'Player', 'Admin').

        Returns
        -------
        RegisteredUser
            The created RegisteredUser object with auto-generated ID.
        """

        salt = bcrypt.gensalt()
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

        return self.dao.insert_user(
            username=username,
            role=role,
            hashed_password=hashed_password
        )

    def delete_user(self, id_user: int) -> None:
        """
        Deletes a registered user by ID from the database.

        Parameters
        ----------
        id_user: int
            The ID of the user to delete.
        """
        self.dao.delete_user(id_user)

    def get_user_by_id(self, id_user: int) -> Optional[RegisteredUser]:
        """
        Retrieves a registered user by their primary ID.

        Parameters
        ----------
        id_user: int
            The ID of the user.

        Returns
        -------
        RegisteredUser or None
            The RegisteredUser object if found, otherwise None.
        """
        return self.dao.get_registereduser_by_id(id_user)

    def get_user_by_username(self, username: str) -> Optional[RegisteredUser]:
        """
        Retrieves a registered user by their username (essential for authentication).

        Parameters
        ----------
        username: str
            The username to search for.

        Returns
        --------
        RegisteredUser or None
            The RegisteredUser Business Object if found, otherwise None.
        """
        return self.dao.get_registereduser_by_username(username)

    def list_users(self) -> Optional[List[RegisteredUser]]:
        """
        Retrieves a list of all registered users.

        Returns
        --------
        list[RegisteredUser] or None
            A list of RegisteredUser objects, or None if no users found.
        """
        return self.dao.list_users()

    def update_password(self, id_user: int, new_password: str) -> None:
        """
        Updates the user's password, ensuring the new password is hashed before
        being persisted by the DAO.

        Parameters
        ----------
        id_user : int
            The ID of the user whose password should be updated.
        new_password : str
            The plain text new password.
        """

        salt = bcrypt.gensalt()
        hashed_password = bcrypt.hashpw(new_password.encode('utf-8'), salt).decode('utf-8')

        self.dao.update_password(id_user, hashed_password)

    def authenticate(self, username: str, password: str) -> bool:
        """
        Verifies the provided username and password against the database.

        Parameters
        ----------
        username : str
            The username provided during login.
        password : str
            The plain text password provided during login.

        Returns
        --------
        bool
            True if the username and password match, False otherwise.
        """
        user = self.get_user_by_username(username)

        if not user:
            return False

        try:
            return bcrypt.checkpw(
                password.encode("utf-8"),
                user.hashed_password.encode("utf-8")
            )
        except ValueError:
            return False

    def login(self, username: str, password: str) -> Optional[str]:
        """
        Authenticate and create a session token for the user.

        Parameters
        ----------
        username : str
            The username.
        password : str
            The password.

        Returns
        -------
        str or None
            Session token if successful, None otherwise.
        """
        if not self.authenticate(username, password):
            return None

        user = self.get_user_by_username(username)
        if not user:
            return None

        # Generate unique session token
        token = str(uuid.uuid4())
        self.sessions[token] = user.id_user

        logging.info(f"User {username} (ID: {user.id_user}) logged in successfully.")
        return token

    def logout(self, token: str) -> bool:
        """
        Remove session token and log out the user.

        Parameters
        ----------
        token : str
            The session token to invalidate.

        Returns
        -------
        bool
            True if logout successful, False if token was invalid.
        """
        if token in self.sessions:
            user_id = self.sessions[token]
            del self.sessions[token]
            logging.info(f"User ID {user_id} logged out successfully.")
            return True
        return False

    def get_role(self, id_user: int) -> Optional[str]:
        """
        Retrieves the role for a specified user ID.

        Parameters
        ----------
        id_user: int
            The ID of the user.

        Returns
        --------
        str or None
            The user's role if found, otherwise None.
        """
        return self.dao.get_role(id_user)

    def get_user_by_token(self, token: str) -> Optional[RegisteredUser]:
        """
        Return the RegisteredUser associated with a session token.

        Parameters
        ----------
        token : str
            The session token.

        Returns
        -------
        RegisteredUser or None
            The user object if token is valid, None otherwise.
        """
        id_user = self.sessions.get(token)
        if id_user is None:
            return None
        return self.get_user_by_id(id_user)

    def is_authenticated(self, token: str) -> bool:
        """
        Check if a session token is valid.

        Parameters
        ----------
        token : str
            The session token to check.

        Returns
        -------
        bool
            True if token is valid, False otherwise.
        """
        return token in self.sessions
