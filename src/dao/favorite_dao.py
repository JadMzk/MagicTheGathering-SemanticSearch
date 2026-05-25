from typing import Optional
from src.dao.db_connection import DBConnection
from src.utils.singleton import Singleton
from src.business_object.card import Card
from src.business_object.collection import Collection
import logging


class FavoriteDAO(metaclass=Singleton):
    """
    Data Access Object (DAO) for managing user favorites in the 'favorites' table.
    """
    def __init__(self, db_connector: DBConnection):
        """
        Initialize the FavoriteDAO with a database connection.

        Parameters
        ----------
        db_connector : DBConnection
            The database connection instance.
        """
        self.db_connector = db_connector

    def add_card(self, id_user: int, id_card: int) -> bool:
        """
        Add a card to the user's favorites

        Parameters
        ------------
        id_user: int
            The user's identifier
        id_card: int
            The Card identifier

        Returns
        -------
        bool
            True if the card was added, False if already in favorites.
        """
        try:
            with self.db_connector.connection as connection:
                with connection.cursor() as cursor:

                    # Check if the favorite already exists
                    cursor.execute(
                        """
                        SELECT 1 FROM favorites
                        WHERE id_user = %(id_user)s AND id_card = %(id_card)s
                        """,
                        {"id_user": id_user, "id_card": id_card}
                    )
                    res = cursor.fetchone()

                    if res:
                        return False

                    # Insert if not present
                    cursor.execute(
                        """
                        INSERT INTO favorites (id_user, id_card)
                        VALUES (%(id_user)s, %(id_card)s)
                        """,
                        {"id_user": id_user, "id_card": id_card}
                    )

                    return True
        except Exception as e:
            logging.error(f"Failed to add card {id_card} to favorites for user {id_user}: {e}")
            raise e

    def remove_card(self, id_user: int, id_card: int) -> None:
        """
        Remove a card from the user's favorites.

        Parameters
        ------------
        id_user: int
            The user's identifier
        id_card: int
            The Card identifier

        Returns
        -------
        bool
            True if the card was removed, False if not found in favorites.
        """
        try:
            with self.db_connector.connection as connection:
                with connection.cursor() as cursor:

                    cursor.execute(
                        """
                        SELECT 1 FROM favorites
                        WHERE id_user = %(id_user)s AND id_card = %(id_card)s
                        """,
                        {"id_user": id_user, "id_card": id_card}
                    )
                    res = cursor.fetchone()

                    if res:
                        cursor.execute(
                            """
                            DELETE FROM favorites
                            WHERE id_user = %(id_user)s AND id_card = %(id_card)s
                            """,
                            {"id_user": id_user, "id_card": id_card}
                        )
                        return True
                    else:
                        return False
        except Exception as e:
            logging.error(f"Failed to remove card {id_card} from favorites for user {id_user}: {e}")
            raise e

    def get_favorites_by_user(self, id_user: int) -> Optional[Collection]:
        """
        Fetch all favorite cards for a specific user.

        Parameters
        ----------
        id_user : int
            The user's identifier.

        Returns
        -------
        Collection or None
            A Collection containing the user's favorite cards, or None if no favorites exist.
        """
        try:
            with self.db_connector.connection as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        SELECT c.id_card,
                               c.id_card_magic,
                               c.card_name,
                               c.mana_cost,
                               c.text,
                               c.power,
                               c.toughness,
                               c.mana_value
                        FROM favorites f
                        JOIN cards c ON f.id_card = c.id_card
                        WHERE f.id_user = %(id_user)s;
                        """,
                        {"id_user": id_user},

                    )
                    res = cursor.fetchall()
                    if not res:
                        return None
                    if res:
                        list_favorites = []
                        for card in res:
                            cursor.execute(
                                """
                                SELECT type_name
                                FROM card_types
                                JOIN types USING(id_type)
                                WHERE id_card_magic = %(id_card_magic)s;
                                """,
                                {"id_card_magic": card["id_card_magic"]}
                            )
                            res1 = cursor.fetchall()
                            card_types = [types["type_name"] for types in res1]
                            cursor.execute(
                                """
                                SELECT subtype_name
                                FROM card_subtypes
                                JOIN subtypes USING(id_subtype)
                                WHERE id_card_magic = %(id_card_magic)s;
                                """,
                                {"id_card_magic": card["id_card_magic"]}
                            )
                            res2 = cursor.fetchall()
                            card_subtypes = [subtypes["subtype_name"] for subtypes in res2]
                            cursor.execute(
                                """
                                SELECT supertype_name
                                FROM card_supertypes
                                JOIN supertypes USING(id_supertype)
                                WHERE id_card_magic = %(id_card_magic)s;
                                """,
                                {"id_card_magic": card["id_card_magic"]}
                            )
                            res3 = cursor.fetchall()
                            card_supertypes = [supertypes["supertype_name"]
                                               for supertypes in res3]
                            fav_card = Card(
                                id_card=card["id_card"],
                                id_card_magic=card["id_card_magic"],
                                card_name=card["card_name"],
                                mana_cost=str(card["mana_cost"]),
                                mana_value=card["mana_value"],
                                types=card_types,
                                subtypes=card_subtypes,
                                supertypes=card_supertypes,
                                text=str(card["text"]),
                                power=str(card["power"]),
                                toughness=str(card["toughness"])
                            )
                            list_favorites.append(fav_card)
                        favorites = Collection(list_favorites)
                        return favorites
        except Exception as e:
            logging.error(f"Failed to fetch favorites for user {id_user}: {e}")
            raise e
