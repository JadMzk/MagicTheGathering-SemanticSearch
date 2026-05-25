from src.business_object.registered_user import RegisteredUser


class Player(RegisteredUser):
    """
    Represents a regular registered user of the application.

    A `Player` can manage their own decks and favorite cards,
    but does not have administrative privileges (unlike `Admin` users).

    - Create, modify, and delete personal decks.
    - Add or remove cards from their favorites.
    - Interact with the application's core features (search, filter, etc.).

    Parameters
    ----------
    id_user : int
        Unique identifier of the user in the database.
    username : str
        The player's login name.
    hashed_password : str
        Hashed password used for authentication (bcrypt).
    role : str
        Ignored. A Player always has the role "player".
    """
    def __init__(self, id_user: int, username: str, hashed_password: str, role: str = None):
        super().__init__(id_user, username, hashed_password, role=role)
        self.role = "Player"

    def __repr__(self) -> str:
        return (f"<Player {self.username} | id_user: {self.id_user}>")

    def __str__(self) -> str:
        return f"The player '{self.username}' is registered with the ID {self.id_user}."
