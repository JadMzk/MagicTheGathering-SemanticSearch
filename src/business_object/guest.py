from src.business_object.user import User


class Guest(User):
    """
    Represents an anonymous user (not stored in the database).
    Used for read-only actions and temporary sessions.

    Parameters
    ----------
    id_session : int | None
        Unique identifier of the session.
    """
    def __init__(self, id_session=None):
        if not isinstance(id_session, int):
            raise TypeError("id_session must be a integer.")
        super().__init__(id_user=None)

        self.id_session = id_session
        self.role = "Guest"

    def __repr__(self) -> str:
        return f"<Guest: Id session: {self.id_session} >"

    def __str__(self) -> str:
        return "Guest user (read-only)"
