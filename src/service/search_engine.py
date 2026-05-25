from typing import Optional, List, Any
from src.business_object.card import Card
from src.dao.card_dao import CardDAO
import src.utility as u
from random import randint


class SearchEngine:
    """
    Service class for performing card search and filtering operations using
    various strategies: by ID, exact name, semantic similarity, and attributes.
    """

    def __init__(self):
        """Initialize the SearchEngine with DAO and log service."""
        self.dao = CardDAO()

    def search_by_id(self, id_card: int) -> Optional[Card]:
        """
        Search for a card by its unique identifier.

        Parameters
        ----------
        id_card : int
            The card's unique identifier.

        Returns
        -------
        Card or None
            The Card object if found, otherwise None.
        """
        try:
            res = self.dao.get_by_parameter("id_card", id_card)
            return res[0] if res else None
        except Exception:
            return None

    def search_by_name(self, card_name: str) -> Optional[Card]:
        """
        Search for a card by its exact name.

        Parameters
        ----------
        card_name : str
            The card's name.

        Returns
        -------
        Card or None
            The Card object if found, otherwise None.
        """
        try:
            res = self.dao.get_by_parameter("card_name", card_name)
            return res[0] if res else None
        except Exception:
            return None

    def filter_cards(self, parameter: str, value: Any) -> Optional[List[Card]]:
        """
        Filter cards based on a given parameter and value.

        Parameters
        ----------
        parameter : str
            The parameter name to filter by.
        value : Any
            The value to match for the parameter.

        Returns
        -------
        list[Card] or None
            A list of matching Card objects, empty list if none found, or None on error.
        """
        if not isinstance(parameter, str):
            raise TypeError("Parameter name must be a string.")
        if value is None:
            raise ValueError("A value must be provided for filtering")

        try:
            cards = self.dao.get_by_parameter(parameter, value)
            return cards if cards else []
        except Exception:
            return None

    def semantic_search_description(self, query: str, nb: int = 5,
                                    embedding_type: str = "general") -> List[Card]:
        """
        Perform semantic search using embeddings to find similar cards.

        Parameters
        ----------
        query : str
            The search query text.
        nb : int, optional
            Number of results to return (default is 5).
        embedding_type : str, optional
            Type of embedding to use: "general" or "description" (default is "general").

        Returns
        -------
        list[Card]
            A list of Card objects ranked by semantic similarity, or empty list on error.
        """
        try:
            vector = u.embedding(query)
            cards = self.dao.find_by_embedding(vector, nb, embedding_type=embedding_type)
            return cards
        except Exception:
            return []

    def random(self) -> Optional[Card]:
        """
        Retrieve a random card from the database.

        Returns
        -------
        Card or None
            A random Card object if found, otherwise None.
        """
        max_id = self.dao.get_max_id()
        id_card = randint(1, max_id)
        try:
            res = self.dao.get_by_parameter("id_card", id_card)
            return res[0] if res else None
        except Exception:
            return None
