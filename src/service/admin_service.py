from src.business_object.admin import Admin
from src.business_object.card import Card
from src.service.registered_user_service import RegisteredUserService
from src.dao.card_dao import CardDAO
from src.dao.format_dao import FormatDAO


class AdminService:
    """Service class for handling Admin operations
    (inherits all Player operations + admin-only).

    Parameters
    ----------
    admin : Admin
        The admin user performing the operations.
    registered_user_service : RegisteredUserService
        Service used to manage and retrieve user information.
    card_dao : CardDAO
        Data access object for card-related operations.
    format_dao : FormatDAO
        Data access object for format-related operations.
    """

    def __init__(self, admin: Admin, registered_user_service: RegisteredUserService,
                 card_dao: CardDAO, format_dao: FormatDAO):
        self.admin = admin
        self.registered_user_service = registered_user_service
        self.card_dao = card_dao
        self.format_dao = format_dao

    def create_user(self, username: str, password: str, role: str = "Player"):
        """
        Create a new registered user in the system (Player or Admin).
        Only an admin can perform this action.

        Parameters
        ----------
        username : str
            Username of the new user.
        password : str
            Password of the new user.
        role : str
            Role of the new user: 'Player' or 'Admin'.

        Returns
        -------
        RegisteredUser
            The newly created user object.
        """
        if not all(isinstance(x, str) for x in [username, role, password]):
            raise TypeError("Username, password, and role must be strings")

        if self.admin.role.lower() != "admin":
            raise ValueError("Only an admin can create users")

        if role not in ("Player", "Admin"):
            raise ValueError("Role must be 'Player' or 'Admin'")

        existing_user = self.registered_user_service.get_user_by_username(username)
        if existing_user:
            raise ValueError(f"Username '{username}' is already taken")

        try:
            new_user = self.registered_user_service.insert_user(username=username,
                                                                password=password, role=role)

            return new_user

        except Exception as e:
            raise RuntimeError(f"Failed to create user: {e}")

    def delete_user(self, id_user: int):
        """
        Delete a user by their ID.

        Parameters
        ----------
        id_user : int
            The identifier of the user to delete.
        """
        if not isinstance(id_user, int):
            raise TypeError("id_user must be an integer")

        user = self.registered_user_service.get_user_by_id(id_user)
        if not user:
            raise ValueError(f"No user found with id {id_user}")

        try:
            self.registered_user_service.delete_user(id_user)

        except Exception as e:
            raise RuntimeError(f"Failed to delete user: {e}")

    def get_user_by_id(self, id_user: int):
        """
        Retrieve a user by their ID.

        Parameters
        ----------
        id_user : int
            The identifier of the user to retrieve.

        Returns
        -------
        RegisteredUser
            The user object if found.
        """
        if not isinstance(id_user, int):
            raise TypeError("id_user must be an integer")

        user = self.registered_user_service.get_user_by_id(id_user)
        if not user:
            raise LookupError(f"No user found with id {id_user}")
        return user

    def get_user_role(self, id_user: int):
        """
        Retrieve the role of a user.

        Parameters
        ----------
        id_user : int
            The identifier of the user.

        Returns
        -------
        str
            The user's role.
        """
        if not isinstance(id_user, int):
            raise TypeError("id_user must be an integer")

        role = self.registered_user_service.get_role(id_user)
        if not role:
            raise LookupError(f"No role found for user id {id_user}")
        return role

    def list_users(self):
        """
        List all registered users in the system.

        Returns
        -------
        list[RegisteredUser]
            A list of all registered users.
        """
        users = self.registered_user_service.list_users()
        if not users:
            raise LookupError("No users found in the system")
        return users

    def add_card(self, card: Card):
        """
        Add a new card to the database.

        Parameters
        ----------
        card : Card
            Card object to add to the database.
        """
        if not isinstance(card, Card):
            raise TypeError("Expected a Card instance")
        try:
            self.card_dao.insert_card(card)

        except Exception as e:
            raise RuntimeError(f"Failed to add card: {e}")

    def remove_card(self, card_id: int):
        """
        Remove a card from the database.

        Parameters
        ----------
        card_id : int
            Id of the card to remove from the database.
        """
        if not isinstance(card_id, int):
            raise TypeError("card_id must be an integer")

        card = self.card_dao.get_by_parameter("id_card", card_id)
        if not card:
            raise LookupError(f"No card found with id {card_id}")

        try:
            self.card_dao.delete_card(card_id)

        except Exception as e:
            raise RuntimeError(f"Failed to remove card: {e}")
