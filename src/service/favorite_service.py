from typing import Optional
from src.dao.favorite_dao import FavoriteDAO
from src.business_object.favorite import Favorite
from src.service.collection_service import CollectionService
import logging


class FavoriteService(CollectionService):
    """
    Service class for managing a user's collection of favorite cards.
    Handles business logic for adding, removing, and retrieving favorite cards.

    Parameters
    ----------
    favorite_dao : FavoriteDAO
        Data access object for favorite operations.
    """

    def __init__(self, favorite_dao: FavoriteDAO):
        self.dao = favorite_dao

    def add_card(self, id_user: int, id_card: int) -> bool:
        """
        Adds a card ID to the specified user's favorites list in the database.

        Parameters
        ----------
        id_user: int
            The ID of the user.
        id_card: int
            The ID of the card to mark as favorite.

        Returns
        --------
        bool
            True if the operation succeeded, False otherwise.
        """
        try:
            return self.dao.add_card(id_user, id_card)
        except Exception as e:
            logging.error(f"Error adding favorite: {e}")
            return False

    def remove_card(self, id_user: int, id_card: int) -> bool:
        """
        Removes a card ID from the specified user's favorites list in the database.

        Parameters
        ----------
        id_user: int
            The ID of the user.
        id_card: int
            The ID of the card to remove from favorite.

        Returns
        -------
        bool
            True if the operation succeeded, False otherwise.
        """
        try:
            return self.dao.remove_card(id_user, id_card)
        except Exception as e:
            logging.error(f"Error removing card {id_card} from user {id_user}'s favorites: {e}")
            return False

    def list_items(self, id_user: int) -> Optional[Favorite]:
        """
        Retrieves all favorite cards for a given user, encapsulated in a Favorite business object.

        Parameters
        ----------
        id_user: int
            The ID of the user.

        Returns
        -------
        Favorite or None
            The Favorite object containing all favorite cards if found, otherwise None.
        """
        try:
            return self.dao.get_favorites_by_user(id_user)
        except Exception as e:
            logging.error(f"Error fetching favorites for user {id_user}: {e}")
            return None

