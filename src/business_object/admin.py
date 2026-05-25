from src.business_object.player import Player


class Admin(Player):
    """
    Represents an administrator user.

    An `Admin` has elevated privileges compared to regular players.
    They can add or remove cards and formats, as well as consult system logs.

    Responsibilities
    ----------------
    - Manage cards (add, update, delete).
    - Manage formats (create, edit, remove).
    - Access and review system logs.

    Parameters
    ----------
    id_user : int
        Unique identifier of the user in the database.
    username : str
        The administrator's login name.
    hashed_password : str
        Hashed password used for authentication (bcrypt).
    """
    def __init__(self, id_user: int, username: str, hashed_password: str):
        super().__init__(id_user, username, hashed_password, role="Admin")
        self.role = "Admin"

    def __repr__(self) -> str:
        return (f"<Admin {self.username} | id_user: {self.id_user}>")

    def __str__(self) -> str:
        return f"The admin '{self.username}' is registered with the ID {self.id_user}."
