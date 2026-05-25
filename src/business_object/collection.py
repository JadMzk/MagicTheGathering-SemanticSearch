from src.business_object.card import Card
from abc import ABC
from typing import List


class Collection(ABC):
    """
    Abstract base class representing a collection of cards.

    Parameters
    ----------
    cards : list[Card]
        The list of Card objects contained in the collection.
    """
    def __init__(self, cards: List[Card]):
        if not (
            isinstance(cards, list)
            and all(isinstance(card, Card) for card in cards)
        ):
            raise TypeError("Collection should be a list of cards.")
        self._cards = cards

    def remove_card(self, card: Card):
        """
        Removes a specified Card object instance from the collection.

        Parameters
        ----------
        card : Card
            The Card object to remove.
        """
        try:
            self._cards.remove(card)
        except ValueError:
            raise ValueError("The card you are trying to remove is not in Collection.")

    def add_card(self, card: Card):
        """
        Adds a single Card object to the collection.

        Parameters
        ----------
        card : Card
            The Card object to add.
        """
        if not isinstance(card, Card):
            raise TypeError("The card you are trying to add is not an object Card.")
        self._cards.append(card)

    @property
    def cards(self) -> List[Card]:
        return self._cards

    def __len__(self) -> int:
        """Enables the use of len(collection) to get the number of cards."""
        return len(self._cards)
