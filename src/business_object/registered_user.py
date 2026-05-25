from src.business_object.user import User


class RegisteredUser(User):
    """
    Represents a registered user stored in the database.

    A `RegisteredUser` has login credentials (username and password hash)
    and serves as a base class for specific user types such as `Player` and `Admin`.

    Parameters
    ----------
    id_user : int
        Unique identifier of the user in the database.
    username : str
        The user's login name.
    hashed_password : str
        Hashed password used for authentication.
    role : str
        Role of the user.
    """
    def __init__(self, id_user: int, username: str, hashed_password: str, role: str = None):
        super().__init__(id_user)
        self.role = role if role else "RegisteredUser"
        if not isinstance(username, str):
            raise TypeError("username should be a string.")
        if not isinstance(hashed_password, str):
            raise TypeError("hashed_password should be a string.")
        self.username = username
        self.hashed_password = hashed_password

    def __repr__(self) -> str:
        return f"<RegisteredUser: {self.username} | id_user: {self.id_user}>"

    def __str__(self) -> str:
        return (
            f"The user '{self.username}' is registered with the ID {self.id_user}.")
