from src.business_object.collection import Collection
from src.business_object.card import Card
from collections import Counter
from typing import List, Optional, Dict


class Deck(Collection):
    """
    Represents a deck of Magic: The Gathering cards.

    A `Deck` is a specialized `Collection` that groups a set of `Card` objects
    under a name, an identifier, and an existing `Format`.

    Parameters
    ----------
    cards : list[Card]
        List of `Card` objects contained in the deck.
    id_format : int
        Identifier of the Format defining the deck rules.
    id_user : int
        Unique identifier of the owner of the deck.
    deck_name : str, optional
        Name of the deck (default is None).
    id_deck : int, optional
        Unique identifier for the deck (default is None).
    """

    def __init__(
        self,
        cards: List[Card],
        id_format: int,
        id_user: int,
        deck_name: Optional[str] = None,
        id_deck: Optional[int] = None
    ):
        super().__init__(cards)
        if id_deck is not None and not isinstance(id_deck, int):
            raise TypeError("The id of the deck is not an integer.")
        if deck_name is not None and not isinstance(deck_name, str):
            raise TypeError("The name of the deck is not a string.")
        if not isinstance(id_format, int):
            raise TypeError("The format ID must be an integer.")
        if not isinstance(id_user, int):
            raise TypeError("The user ID must be an integer.")

        self._id_deck = id_deck
        self._deck_name = deck_name
        self._id_format = id_format
        self.id_user = id_user

    @property
    def id_deck(self):
        return self._id_deck

    @id_deck.setter
    def id_deck(self, new_id: int):
        """Allows the DAO to assign the ID after database insertion.

        Parameters
        ----------
        new_id: int
            The new ID assigned to the deck.
        """
        if not isinstance(new_id, int):
            raise TypeError("The new deck ID must be an integer.")
        self._id_deck = new_id

    @property
    def deck_name(self):
        return self._deck_name

    @property
    def id_format(self):
        return self._id_format

    @property
    def deck_to_dict(self) -> Dict[int, int]:
        """
        Returns a dictionary representing the deck's content.
        The dictionary maps each card ID to the number of copies
        of that card present in the deck.

        Returns
        -------
        dict[int, int]
            A dictionary of the form {card_id: number_of_copies}.
        """
        card_ids = [card.id_card for card in self.cards]
        id_count_dict = Counter(card_ids)

        return dict(id_count_dict)

    def __repr__(self) -> str:
        return f"Deck(id_deck={self._id_deck}, name='{self._deck_name}', cards={len(self.cards)})"

    def __str__(self) -> str:
        deck_name = self._deck_name if self._deck_name is not None else "Unnamed Deck"
        deck_id = self._id_deck if self._id_deck is not None else "N/A"
        nb_cards = len(self._cards) if hasattr(self, "_cards") else 0

        return (
            f"Deck: {deck_name}\n"
            f"Format: {self.id_format}\n"
            f"Number of cards: {nb_cards}\n"
            f"Deck ID: {deck_id}"
        )
