from src.business_object.card import Card
from typing import Optional, List


class Format:
    """
    Represents a deck format in Magic: The Gathering.

    A `Format` defines the rules that a deck must follow, such as the
    minimum and maximum number of cards allowed, the maximum number
    of copies per card, and which cards are banned.

    This class is used by `Deck` objects to ensure their validity
    through format-specific constraints.

    Parameters
    ----------
    id_format : int, optional
        Unique identifier of the format (default is None).
    format_name : str
        Name of the format.
    min_size : int, optional
        Minimum number of cards required in a valid deck (default is 1).
    max_size : int, optional
        Maximum number of cards allowed in a valid deck (default is 100).
    max_copies : int, optional
        Maximum number of copies allowed per individual card (default is 100).
    banned_cards : list[Card], optional
        List of `Card` objects banned in this format (default is None).
    """

    def __init__(
        self,
        format_name: str,
        min_size: int = 1,
        max_size: int = 100,
        max_copies: int = 100,
        banned_cards: Optional[List[Card]] = None,
        id_format: Optional[int] = None
    ):

        if id_format is not None and not isinstance(id_format, int):
            raise TypeError("The id of the format must be an int or None.")
        if not isinstance(format_name, str):
            raise TypeError("The name of the format is not a string.")
        if not isinstance(min_size, int):
            raise TypeError("The min_size argument of the format is not an integer.")
        if not isinstance(max_size, int):
            raise TypeError("The max_size argument of the format is not an integer.")
        if not isinstance(max_copies, int):
            raise TypeError("The max_copies argument of the format is not an integer.")
        if banned_cards is not None and not (
           isinstance(banned_cards, list)
           and all(isinstance(card, Card) for card in banned_cards)):
            raise TypeError("The list of banned cards of the format is not a list of cards.")
        if min_size < 1:
            raise ValueError("The minimum size of the format should be at least 1.")
        if min_size > max_size:
            raise ValueError("The minimum number of cards required cannot be greater than the "
                             "maximum.")
        if max_copies > max_size:
            raise ValueError("The maximum number of copies required cannot be greater than "
                             "the maximum number of cards.")

        self._id_format = id_format
        self._format_name = format_name
        self._min_size = min_size
        self._max_size = max_size
        self._max_copies = max_copies
        self._banned_cards = banned_cards or []

    def __repr__(self) -> str:
        return (
                f"<Format: {self.format_name} | id: {self.id_format} | min: {self.min_size} | "
                f"max: {self.max_size} | copies: {self.max_copies} >"
               )

    def __str__(self) -> str:
        banned_names = ", ".join(card.card_name for card in self._banned_cards)
        return (
                f"Format '{self._format_name}' allows between {self._min_size} "
                f"and {self._max_size} cards. "
                f"Up to {self._max_copies} copies per card are allowed, "
                f"and {len(self._banned_cards)} cards are banned : {banned_names}"
                )

    @property
    def id_format(self):
        return self._id_format

    @property
    def format_name(self):
        return self._format_name

    @property
    def min_size(self):
        return self._min_size

    @property
    def max_size(self):
        return self._max_size

    @property
    def max_copies(self):
        return self._max_copies

    @property
    def banned_cards(self):
        return self._banned_cards
