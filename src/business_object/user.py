from abc import ABC, abstractmethod


class User(ABC):
    """
    Abstract base class representing a user of the application.

    This class defines the minimal interface that all user types
    (`RegisteredUser`, `Player`, `Admin`, `Guest`) must implement.
    It ensures a consistent structure for user identification and role management.

    Parameters
    ----------
    id_user : int | None
        Unique identifier of the user (None for non-registered users).
    """
    def __init__(self, id_user: int or None):
        if id_user is not None and not isinstance(id_user, int):
            raise TypeError("id_user should be an integer.")
        self.id_user = id_user

    @abstractmethod
    def __repr__(self) -> str:
        pass

    @abstractmethod
    def __str__(self) -> str:
        pass
