from typing import List, Optional
from src.dao.db_connection import DBConnection
from src.utils.singleton import Singleton
from src.business_object.deck import Deck
from src.dao.utils_dao import build_card_from_id
import logging


class DeckDAO(metaclass=Singleton):
    """
    Data Access Object (DAO) for managing Deck objects.
    Communicates with the 'decks' and 'deck_cards' tables.
    """
    def __init__(self, db_connector=DBConnection()):
        """
        Initialize the DeckDAO with a database connection.

        Parameters
        ----------
        db_connector : DBConnection
            The database connection instance.
        """
        self.db_connector = db_connector

    def insert_deck(self, deck: Deck) -> int:
        """
        Inserts a deck into the 'decks' table, and its cards into the
        'deck_cards' table in an atomic transaction.

        Parameters
        ----------
        deck: Deck
            The complete Deck Business Object.

        Returns
        -------
        int
            The automatically generated ID of the new deck.
        """
        try:
            with self.db_connector.connection as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        INSERT INTO decks (id_user, deck_name, id_format)
                        VALUES (%(id_user)s, %(deck_name)s, %(id_format)s)
                        RETURNING id_deck
                        """,
                        {"id_user": deck.id_user,
                         "deck_name": deck.deck_name,
                         "id_format": deck.id_format}
                    )
                    res = cursor.fetchone()
                    id_deck = res["id_deck"]

                    card_counts = deck.deck_to_dict

                    card_data = [
                        {"id_deck": id_deck, "id_card": card_id, "quantity": quantity}
                        for card_id, quantity in card_counts.items()
                    ]

                    if card_data:
                        insert_cards_query = """
                            INSERT INTO deck_cards (id_deck, id_card, quantity)
                            VALUES (%(id_deck)s, %(id_card)s, %(quantity)s)
                        """
                        cursor.executemany(insert_cards_query, card_data)

                    return id_deck

        except Exception as e:
            logging.error(f"Failed to insert deck {deck.deck_name}: {e}")
            raise e

    def remove_card_from_deck(self, id_deck: int, id_card: int, quantity: int = 1):
        """
        Removes a specified quantity of a card from a deck.
        Deletes the entry if the resulting quantity is zero or less.
        """
        try:
            with self.db_connector.connection as connection:
                with connection.cursor() as cursor:
                    # Decrease the quantity
                    cursor.execute(
                        """
                        UPDATE deck_cards
                        SET quantity = quantity - %(quantity)s
                        WHERE id_deck = %(id_deck)s AND id_card = %(id_card)s
                        RETURNING quantity;
                        """,
                        {
                            "id_deck": id_deck,
                            "id_card": id_card,
                            "quantity": quantity
                        }
                    )

                    result = cursor.fetchone()

                    if result and result["quantity"] <= 0:
                        cursor.execute(
                            """
                            DELETE FROM deck_cards
                            WHERE id_deck = %(id_deck)s AND id_card = %(id_card)s;
                            """,
                            {"id_deck": id_deck, "id_card": id_card}
                        )
        except Exception as e:
            logging.error(f"Failed to remove card {id_card} from deck {id_deck}: {e}")
            raise e

    def add_card_to_deck(self, id_deck: int, id_card: int, quantity: int = 1):
        """
        Adds a card to a deck (or updates the quantity if the card is already present).
        """
        try:
            with self.db_connector.connection as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        INSERT INTO deck_cards (id_deck, id_card, quantity)
                        VALUES (%(id_deck)s, %(id_card)s, %(quantity)s)
                        ON CONFLICT (id_deck, id_card) DO UPDATE
                        SET quantity = deck_cards.quantity + EXCLUDED.quantity;
                        """,
                        {
                            "id_deck": id_deck,
                            "id_card": id_card,
                            "quantity": quantity
                        }
                    )
        except Exception as e:
            logging.error(f"Failed to add card {id_card} to deck {id_deck}: {e}")
            raise e

    def get_deck_by_id(self, id_deck: int) -> Optional[Deck]:
        """
        Retrieve a deck by its id. WARNING: Highly inefficient approach.
        """
        with self.db_connector.connection as connection:
            with connection.cursor() as cursor:

                cursor.execute(
                    """
                    SELECT *
                    FROM decks d
                    WHERE d.id_deck = %(id_deck)s
                    """,
                    {"id_deck": id_deck},
                )
                res = cursor.fetchone()
                if not res:
                    return None

                id_format = res["id_format"]

                cursor.execute(
                    """
                    SELECT id_card, quantity
                    FROM deck_cards
                    WHERE id_deck = %(id_deck)s
                    """,
                    {"id_deck": id_deck}
                )
                card_rows = cursor.fetchall()
                deck_cards = []
                for row in card_rows:
                    card = build_card_from_id(cursor=cursor, card_id=row["id_card"])
                    deck_cards.extend([card] * row["quantity"])

                deck = Deck(
                    id_deck=res["id_deck"],
                    id_user=res["id_user"],
                    deck_name=res["deck_name"],
                    id_format=id_format,
                    cards=deck_cards
                )
                return deck

    def get_deck_by_user(self, id_user: int) -> Optional[List[Deck]]:
        """
        Retrieves all decks created by a user.

        Parameters
        ----------
        id_user : int
            The unique identifier of the user.

        Returns
        -------
        Optional[List[Deck]]
            A list of Deck objects belonging to the user, or an empty list if none found.
        """
        with self.db_connector.connection as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT *
                    FROM decks d
                    WHERE d.id_user = %(id_user)s
                    """,
                    {"id_user": id_user},
                )
                decks_values = cursor.fetchall()
                if not decks_values:
                    return []

                decks = []
                for decks_values_dict in decks_values:
                    id_deck = decks_values_dict["id_deck"]
                    id_format = decks_values_dict["id_format"]

                    cursor.execute(
                        """
                        SELECT id_card, quantity
                        FROM deck_cards
                        WHERE id_deck = %(id_deck)s
                        """,
                        {"id_deck": id_deck}
                    )
                    card_rows = cursor.fetchall()
                    deck_cards = []
                    for row in card_rows:
                        card = build_card_from_id(cursor=cursor, card_id=row["id_card"])
                        deck_cards.extend([card] * row["quantity"])

                    deck = Deck(
                        id_deck=id_deck,
                        deck_name=decks_values_dict["deck_name"],
                        id_format=id_format,
                        cards=deck_cards,
                        id_user=decks_values_dict["id_user"]
                    )
                    decks.append(deck)
                return decks

    def delete_deck(self, id_deck: int):
        """
        Delete a deck from the decks table, and the corresponding cards
        in the deck cards table.

        Parameters
        ------------
        id_deck: int
            the identfier of the deck to delete
        """
        try:
            with self.db_connector.connection as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        DELETE FROM decks
                        WHERE id_deck = %(id_deck)s
                        """,
                        {"id_deck": id_deck}
                    )
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        DELETE FROM deck_cards
                        WHERE id_deck = %(id_deck)s
                        """,
                        {"id_deck": id_deck}
                    )
        except Exception as e:
            logging.error(f"Failed to delete deck {id_deck}: {e}")
            raise e

    def update_deck(self, deck: Deck):
        """
        Updates a deck's metadata and completely replaces its card list (atomic operation).

        Parameters
        ----------
        deck : Deck
            The Deck object containing updated information and the new card list.
        """
        try:
            with self.db_connector.connection as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        UPDATE decks
                        SET id_format = %(id_format)s
                        WHERE id_deck = %(id_deck)s;
                        """,
                        {"id_deck": deck.id_deck,
                         "id_format": deck.id_format},
                    )
                    cursor.execute(
                        """
                        DELETE FROM deck_cards
                        WHERE id_deck = %(id_deck)s;
                        """,
                        {"id_deck": deck.id_deck}
                    )
                    new_cards_dict = deck.deck_to_dict
                    card_data = [
                        {
                            "id_deck": deck.id_deck,
                            "id_card": id_card,
                            "quantity": quantity,
                        }
                        for id_card, quantity in new_cards_dict.items()
                    ]

                    insert_query = """
                        INSERT INTO deck_cards (id_deck, id_card, quantity)
                        VALUES (%(id_deck)s, %(id_card)s, %(quantity)s)
                    """
                    if card_data:
                        cursor.executemany(insert_query, card_data)
        except Exception as e:
            logging.error(f"Failed to update deck {deck.id_deck}: {e}")
            raise e

    def count_deck_by_users(self, id_user: int) -> Optional[int]:
        """
        Counts how many decks a user has created.

        Parameters
        ----------
        id_user: int
            The user's id.

        Returns
        -------
        Optional[int]
            The number of decks, or 0 if none found.
        """
        with self.db_connector.connection as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT COUNT(*)
                    FROM decks d
                    WHERE d.id_user = %(id_user)s
                    """,
                    {"id_user": id_user},
                )
                res = cursor.fetchone()
                nb_decks = res["count"]
                return nb_decks if res else 0
