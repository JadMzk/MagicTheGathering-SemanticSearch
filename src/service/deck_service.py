from typing import Optional, Set, List
from collections import Counter
from src.business_object.deck import Deck
from src.business_object.card import Card
from src.dao.deck_dao import DeckDAO
from src.dao.card_dao import CardDAO
from src.dao.format_dao import FormatDAO
from src.dao.favorite_dao import FavoriteDAO
from src.business_object.format import Format
from src.service.collection_service import CollectionService
from src.business_object.favorite import Favorite
import random
import logging

logging.basicConfig(level=logging.INFO)


class DeckService(CollectionService):
    """Service class for managing player decks.

    Parameters
    ----------
    deck_dao : DeckDAO
        Data access object for deck operations.
    format_dao : FormatDAO
        Data access object for format operations.
    card_dao : CardDAO
        Data access object for card operations.
    favorite_dao : FavoriteDAO
        Data access object for favorite operations.
    """

    def __init__(self,
                 deck_dao: DeckDAO,
                 format_dao: FormatDAO,
                 card_dao: CardDAO,
                 favorite_dao: FavoriteDAO):

        self.dao = deck_dao
        self.format_dao = format_dao
        self.card_dao = card_dao
        self.favorite_dao = favorite_dao

    def validate_deck(self, deck: Deck) -> bool:
        """
        Validates whether the Deck Business Object (BO) complies with the rules of its format
        by retrieving the complete Format object via the ID stored in deck.id_format.

        Parameters
        ----------
        deck : Deck
            The Deck object to validate.

        Returns
        -------
        bool
            True if the deck complies with all format rules, error otherwise.
        """
        if not isinstance(deck, Deck):
            logging.error("Input must be a Deck instance.")
            raise TypeError("Input must be a Deck instance.")

        deck_format = self.format_dao.get_format_by_id(deck.id_format)

        if not deck_format:
            raise ValueError(f"Format with ID {deck.id_format} not found.")

        current_size = len(deck.cards)

        if current_size < deck_format.min_size or current_size > deck_format.max_size:
            logging.warning(f"Validation failed: Deck size {current_size} is outside"
                            f" the bounds [{deck_format.min_size}, {deck_format.max_size}].")
            raise ValueError(f"Validation failed: Deck size {current_size} is outside"
                             f" the bounds [{deck_format.min_size}, {deck_format.max_size}].")
        try:
            banned_ids: Set[int] = {card.id_card for card in deck_format.banned_cards}
            card_counts = Counter(c.id_card for c in deck.cards)

            for card_id, copies in card_counts.items():

                if card_id in banned_ids:
                    logging.warning(f"Validation failed: Card ID {card_id} is banned.")
                    raise ValueError(f"Validation failed: Card ID {card_id} is banned.")

                if copies > deck_format.max_copies:
                    logging.warning(f"Validation failed: Card ID {card_id} has {copies} copies, "
                                    f"exceeding limit of {deck_format.max_copies}.")
                    raise ValueError(f"Validation failed: Card ID {card_id} has {copies} copies, "
                                     f"exceeding limit of {deck_format.max_copies}.")

        except AttributeError as e:
            logging.error(f"Attribute error during format validation check: {e}")
            return False

        return True

    def submit_new_deck(self, id_format: int, id_user: int, deck_name: str,
                        card_ids: List[int]) -> Optional[Deck]:
        """
        Orchestrates the creation of a complete deck: Retrieves Card BOs,
        creates the Deck BO, validates it, and inserts it into the database.

        Parameters
        ----------
        id_format : int
            The ID of the format the deck must comply with.
        id_user : int
            The ID of the deck owner.
        deck_name : str
            The name of the new deck.
        card_ids : list[int]
            A list of card IDs (allows duplicates for quantity).

        Returns
        -------
        Deck or None
            The created and validated Deck object with its new ID, or None if insertion fails.

        """
        if not card_ids:
            raise ValueError("Cannot create a deck without cards.")
        cards_list: List[Card] = []
        card_counts = Counter(card_ids)

        for card_id, count in card_counts.items():
            card_bo_list = self.card_dao.get_by_parameter("id_card", card_id)
            if not card_bo_list:
                raise ValueError(f"Card ID {card_id} is invalid or not found in the database.")
            card_bo = card_bo_list[0]
            cards_list.extend([card_bo] * count)

        deck_bo = Deck(
            cards=cards_list,
            deck_name=deck_name,
            id_format=id_format,
            id_user=id_user
        )

        deck_bo = self.insert_deck(deck_bo)

        return deck_bo

    def insert_deck(self, deck: Deck) -> Optional[Deck]:
        """
        Inserts the complete, validated Deck BO into the database.

        Parameters
        ----------
        deck : Deck
            The validated Deck object to persist.

        Returns
        -------
        Deck or None
            The Deck object with the assigned id_deck from the database, or None on failure.

        """
        if not isinstance(deck, Deck):
            raise TypeError("Input must be a Deck instance.")

        deck_format: Optional[Format] = self.format_dao.get_format_by_id(deck.id_format)
        if deck_format is None:
            raise ValueError(f"The format ID {deck.id_format} specified for the deck does"
                             f" not exist.")

        self.validate_deck(deck)

        try:
            id_deck_result = self.dao.insert_deck(deck=deck)

            if id_deck_result is not None:
                deck.id_deck = id_deck_result
            else:
                raise Exception("Deck insertion failed: DAO did not return a valid ID.")

            return deck

        except Exception as e:
            logging.error(f"Error inserting deck into database: {e}")
            return None

    def delete_deck(self, id_deck: int, id_user: int) -> bool:
        """
        Delete a deck by its ID after checking it belongs to the given user.

        Parameters
        ----------
        id_deck : int
            ID of the deck to delete.
        id_user : int
            ID of the user requesting the deletion.

        Returns
        -------
        bool
            True if the deck was deleted, False otherwise.

        Delete a deck by its ID after checking it belongs to the given user.
        """
        try:
            deck = self.dao.get_deck_by_id(id_deck)

            if deck is None:
                raise ValueError(f"Deck ID {id_deck} not found.")

            if deck.id_user != id_user:
                raise PermissionError(
                    f"User {id_user} is not allowed to delete deck {id_deck}."
                )

            self.dao.delete_deck(id_deck)
            return True

        except ValueError:
            raise
        except PermissionError:
            raise
        except Exception as e:
            logging.error(f"Error deleting deck {id_deck}: {e}")
            return False

    def randomize_deck(
        self,
        id_format: int,
        source: str,
        id_user: Optional[int] = None,
        pool: Optional[List[Card]] = None,
        max_sample_size: int = 500
    ) -> List[Card]:
        """
        Randomly generates a list of deck cards while respecting format rules.
        Uses the specified source ('favorites' or 'global').

        Parameters
        ----------
        id_format : int
            Format ID for size and copy limits.
        source : str
            'favorites' to use user favorites, 'global' for random sample.
        id_user : int, optional
            User ID required if source='favorites'.
        pool : list[Card], optional
            Predefined list of Card objects.
        max_sample_size : int, optional
            Max size of random sample if source='global' (default is 500).

        Returns
        -------
        list[Card]
            A list of Card objects representing the randomly generated deck , or an empty
            list if generation fails.
        """
        format_bo: Optional[Format] = self.format_dao.get_format_by_id(id_format)
        if format_bo is None:
            raise ValueError(f"The format ID {id_format} does not exist.")

        # Build the pool according to source
        if source == "favorites":
            if id_user is None:
                raise ValueError("id_user must be provided when source='favorites'.")
            try:
                favorites_pool: Favorite = self.favorite_dao.get_favorites_by_user(id_user)
                if not favorites_pool or not favorites_pool.cards:
                    raise ValueError(f"User {id_user} has no favorite cards.")
                pool = favorites_pool.cards
            except Exception as e:
                raise ValueError(f"Error retrieving favorites for user {id_user}: {e}")
        elif source == "global":
            if pool is None:
                pool = self.card_dao.get_random_card_sample(max_sample_size)
        else:
            raise ValueError("source must be either 'favorites' or 'global'.")

        if not (isinstance(pool, list) and all(isinstance(card, Card) for card in pool)):
            raise TypeError("The card pool must be a list of Card objects.")

        # Filter banned cards
        banned_ids: Set[int] = {card.id_card for card in format_bo.banned_cards}
        valid_pool = [card for card in pool if card.id_card not in banned_ids]

        if not valid_pool:
            raise ValueError("The filtered pool contains no valid cards for this format.")

        # Check minimum size if using favorites
        if source == "favorites":
            max_possible_favorites = len({card.id_card for card
                                          in valid_pool}) * format_bo.max_copies
            if max_possible_favorites < format_bo.min_size:
                raise ValueError(
                    f"Favorites pool too small to reach minimum format size "
                    f"({format_bo.min_size}). Only {max_possible_favorites} cards possible."
                )

        # Determine deck size
        max_deck_size = format_bo.max_size if format_bo.max_size is not None else len(valid_pool)
        max_possible_size = min(max_deck_size,
                                len({card.id_card for card in valid_pool}) * format_bo.max_copies)
        nb_cards_to_generate = random.randint(format_bo.min_size, max_possible_size)

        # Generate deck
        deck_counts = Counter()
        final_deck_cards: List[Card] = []
        available_cards_to_choose = list(valid_pool)

        while len(final_deck_cards) < nb_cards_to_generate and available_cards_to_choose:
            card = random.choice(available_cards_to_choose)
            card_id = card.id_card

            if deck_counts[card_id] < format_bo.max_copies:
                setattr(card, "source", source)  # Add source attribute dynamically
                final_deck_cards.append(card)
                deck_counts[card_id] += 1

            if deck_counts[card_id] >= format_bo.max_copies:
                available_cards_to_choose = [c for c in available_cards_to_choose
                                             if c.id_card != card_id]

        if len(final_deck_cards) < format_bo.min_size:
            raise ValueError("Random generation could not reach the minimum required size.")

        logging.info(f"Deck generated ({len(final_deck_cards)} cards) from source: {source}.")
        return final_deck_cards

    def add_card(self, deck: Deck, id_card: int, qty: int = 1) -> bool:
        """
        Adds a card (or quantity) to a deck, validates against format rules, and updates
        the database.

        Parameters
        ----------
        deck : Deck
            The Deck BO to modify.
        id_card : int
            The ID of the card to add.
        qty : int, optional
            The number of copies to add (default is 1).

        Returns
        -------
        bool
            True if successful, False if DB update fails.
        """
        format_bo = self.format_dao.get_format_by_id(deck.id_format)

        card_list = self.card_dao.get_by_parameter("id_card", id_card)
        if not card_list:
            raise ValueError(f"Card ID {id_card} not found.")

        card = card_list[0]

        if len(deck.cards) + qty > format_bo.max_size:
            raise ValueError(f"Adding {qty} cards exceeds maximum deck size "
                             f"{format_bo.max_size}.")

        current_count = Counter(c.id_card for c in deck.cards).get(id_card, 0)
        if current_count + qty > format_bo.max_copies:
            raise ValueError(f"Card {id_card} will exceed maximum copies limit "
                             f"({format_bo.max_copies}).")

        banned_ids: Set[int] = {card.id_card for card in format_bo.banned_cards}
        if id_card in banned_ids:
            raise ValueError(f"Card ID {id_card} is banned in format {format_bo.format_name}.")

        for _ in range(qty):
            deck.add_card(card)

        try:
            self.dao.add_card_to_deck(deck.id_deck, card.id_card, qty)
            return True
        except Exception as e:
            logging.error(f"Error adding card to deck {deck.deck_name}: {e}")
            for _ in range(qty):
                deck.remove_card(card)
            return False

    def remove_card(self, deck: Deck, id_card: int, qty: int = 1) -> bool:
        """
        Removes a specified quantity of a card from a deck and updates the database.

        Parameters
        ----------
        deck : Deck
            The Deck BO to modify.
        id_card : int
            The ID of the card to remove.
        qty : int, optional
            The number of copies to remove (default is 1).

        Returns
        -------
        bool
            True if successful, False if DB update fails.
        """
        if not isinstance(deck, Deck):
            raise TypeError("deck must be a Deck.")

        current_count = Counter(c.id_card for c in deck.cards).get(id_card, 0)

        if current_count < qty:
            raise ValueError(f"Cannot remove {qty} copies of card {id_card}. Only {current_count}"
                             f" exist in the deck.")

        cards_to_remove = []
        for card in reversed(deck.cards):
            if card.id_card == id_card and len(cards_to_remove) < qty:
                cards_to_remove.append(card)
        for card in cards_to_remove:
            deck.remove_card(card)

        try:
            self.dao.remove_card_from_deck(deck.id_deck, id_card, qty)
            return True
        except Exception as e:
            logging.error(f"Error removing card from deck {deck.id_deck}: {e}")

        for card in cards_to_remove:
            deck.add_card(card)
        return False

    def get_deck(self, id_deck: int) -> Optional[Deck]:
        """
        Retrieve a complete Deck object by its ID from the database.

        Parameters
        ----------
        id_deck : int
            The primary ID of the deck.

        Returns
        -------
        Deck or None
            The Deck object if found, otherwise None.
        """
        try:
            return self.dao.get_deck_by_id(id_deck)
        except Exception as e:
            logging.error(f"Error fetching deck {id_deck}: {e}")
            return None

    def list_items(self, id_user: int) -> List[Deck]:
        """
        Lists all decks belonging to a given user.

        Parameters
        ----------
        id_user : int
            The ID of the user.

        Returns
        -------
        list[Deck]
            A list of Deck objects, or an empty list if none found or error occurs.
        """
        try:
            return self.dao.get_deck_by_user(id_user) or []
        except Exception as e:
            logging.error(f"Error fetching decks for user {id_user}: {e}")
            return []
