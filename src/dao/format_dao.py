from typing import List, Optional
import logging

from src.dao.db_connection import DBConnection
from src.utils.singleton import Singleton
from src.business_object.format import Format
from src.dao.utils_dao import build_card_from_id


class FormatDAO(metaclass=Singleton):
    """
    Communicate with the format table.
    """

    def __init__(self, db_connector: DBConnection):
        """
        Initialize the FormatDAO with a database connection.

        Parameters
        ----------
        db_connector : DBConnection
            The database connection instance.
        """
        self.db_connector = db_connector

    def get_all_formats(self) -> Optional[List[Format]]:
        """
        Fetch a list of all existing formats.

        Returns
        -------
        list[Format] or None
            A list of Format objects if any exist, otherwise None.
        """
        with self.db_connector.connection as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT *
                    FROM decks_formats;
                    """
                )
                res = cursor.fetchall()
                if not res:
                    return None

                list_formats: List[Format] = []

                for row in res:
                    id_format = row["id_format"]

                    # Get banned cards for this format
                    cursor.execute(
                        """
                        SELECT id_card
                        FROM format_banned_cards
                        WHERE id_format = %(id_format)s;
                        """,
                        {"id_format": id_format}
                    )
                    banned_card_ids = cursor.fetchall()

                    list_banned_cards = []
                    for card_row in banned_card_ids:
                        banned_card = build_card_from_id(cursor, card_row["id_card"])
                        if banned_card:
                            list_banned_cards.append(banned_card)

                    deck_format = Format(
                        id_format=id_format,
                        format_name=row["format_name"],
                        min_size=row["min_size"],
                        max_size=row["max_size"],
                        max_copies=row["max_copies"],
                        banned_cards=list_banned_cards,
                    )
                    list_formats.append(deck_format)

                return list_formats

    def get_format_by_name(self, format_name: str) -> Optional[Format]:
        """
        Fetch a Format using its name.

        Parameters
        ----------
        format_name : str
            The format's name.

        Returns
        -------
        Format or None
            A Format object if found, otherwise None.
        """
        with self.db_connector.connection as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT id_format, format_name, min_size, max_size, max_copies
                    FROM decks_formats
                    WHERE format_name = %(format_name)s;
                    """,
                    {"format_name": format_name},
                )
                format_data = cursor.fetchone()
                if not format_data:
                    return None

                # Get banned cards
                cursor.execute(
                    """
                    SELECT id_card
                    FROM format_banned_cards
                    WHERE id_format = %(id_format)s;
                    """,
                    {"id_format": format_data["id_format"]}
                )
                banned_card_ids = cursor.fetchall()

                banned_cards = []
                for card_row in banned_card_ids:
                    banned_card = build_card_from_id(cursor, card_row["id_card"])
                    if banned_card:
                        banned_cards.append(banned_card)

                deck_format = Format(
                    id_format=format_data["id_format"],
                    format_name=format_data["format_name"],
                    min_size=format_data["min_size"],
                    max_size=format_data["max_size"],
                    max_copies=format_data["max_copies"],
                    banned_cards=banned_cards,
                )
                return deck_format

    def get_format_by_id(self, id_format: int) -> Optional[Format]:
        """
        Fetch a Format using its id.

        Parameters
        ----------
        id_format : int
            The format's ID.

        Returns
        -------
        Format or None
            A Format object if found, otherwise None.
        """
        with self.db_connector.connection as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT id_format, format_name, min_size, max_size, max_copies
                    FROM decks_formats
                    WHERE id_format = %(id_format)s;
                    """,
                    {"id_format": id_format},
                )
                format_data = cursor.fetchone()
                if not format_data:
                    return None

                # Get banned cards
                cursor.execute(
                    """
                    SELECT id_card
                    FROM format_banned_cards
                    WHERE id_format = %(id_format)s;
                    """,
                    {"id_format": format_data["id_format"]}
                )
                banned_card_ids = cursor.fetchall()

                banned_cards = []
                for card_row in banned_card_ids:
                    banned_card = build_card_from_id(cursor, card_row["id_card"])
                    if banned_card:
                        banned_cards.append(banned_card)

                deck_format = Format(
                    id_format=format_data["id_format"],
                    format_name=format_data["format_name"],
                    min_size=format_data["min_size"],
                    max_size=format_data["max_size"],
                    max_copies=format_data["max_copies"],
                    banned_cards=banned_cards,
                )
                return deck_format

    def insert_format(self, deck_format: Format) -> int:
        """
        Inserts a new Format into the database and its banned cards.

        Parameters
        ----------
        deck_format : Format
            The Format object to insert.

        Returns
        -------
        int
            The id_format generated by the database.
        """
        with self.db_connector.connection as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO decks_formats (
                        format_name,
                        min_size,
                        max_size,
                        max_copies
                    )
                    VALUES (
                        %(format_name)s,
                        %(min_size)s,
                        %(max_size)s,
                        %(max_copies)s
                    )
                    RETURNING id_format;
                    """,
                    {
                        "format_name": deck_format.format_name,
                        "min_size": deck_format.min_size,
                        "max_size": deck_format.max_size,
                        "max_copies": deck_format.max_copies
                    },
                )
                result = cursor.fetchone()
                id_format = result["id_format"]

                # Insert banned cards
                for card in deck_format.banned_cards:
                    cursor.execute(
                        """
                        INSERT INTO format_banned_cards (id_format, id_card)
                        VALUES (%(id_format)s, %(id_card)s);
                        """,
                        {"id_format": id_format, "id_card": card.id_card}
                    )
                return id_format

    def delete_format(self, deck_format: Format) -> None:
        """
        Delete a format from the database along with its banned cards.

        Parameters
        ----------
        deck_format : Format
            The Format object to delete.

        Returns
        -------
        None
        """
        with self.db_connector.connection as connection:
            with connection.cursor() as cursor:
                # Delete banned cards first (foreign key constraint)
                cursor.execute(
                    """
                    DELETE FROM format_banned_cards
                    WHERE id_format = %(id_format)s;
                    """,
                    {"id_format": deck_format.id_format}
                )
                # Delete format
                cursor.execute(
                    """
                    DELETE FROM decks_formats
                    WHERE id_format = %(id_format)s;
                    """,
                    {"id_format": deck_format.id_format}
                )

    def update_format(self, deck_format: Format) -> bool:
        """
        Update a format in the decks_formats table and synchronize its banned cards.

        Parameters
        ----------
        deck_format : Format
            The Format object with updated values.

        Returns
        -------
        bool
            True if update was successful, False if format not found or error occurred.
        """
        try:
            with self.db_connector.connection as connection:
                with connection.cursor() as cursor:

                    # 1. Update format details
                    cursor.execute(
                        """
                        UPDATE decks_formats
                        SET format_name = %(format_name)s,
                            min_size = %(min_size)s,
                            max_size = %(max_size)s,
                            max_copies = %(max_copies)s
                        WHERE id_format = %(id_format)s;
                        """,
                        {
                            "id_format": deck_format.id_format,
                            "format_name": deck_format.format_name,
                            "min_size": deck_format.min_size,
                            "max_size": deck_format.max_size,
                            "max_copies": deck_format.max_copies
                        }
                    )

                    # If no row was updated, the format doesn't exist
                    if cursor.rowcount == 0:
                        return False

                    # 2. Synchronize banned cards
                    # a) Retrieve old banned cards
                    cursor.execute(
                        """
                        SELECT id_card
                        FROM format_banned_cards
                        WHERE id_format = %(id_format)s;
                        """,
                        {"id_format": deck_format.id_format}
                    )
                    old_banned_cards = {row["id_card"] for row in cursor.fetchall()}

                    # b) New banned cards from BO
                    new_banned_cards = {card.id_card for card in deck_format.banned_cards}

                    # c) Cards to add
                    cards_to_add = new_banned_cards - old_banned_cards
                    for id_card in cards_to_add:
                        cursor.execute(
                            """
                            INSERT INTO format_banned_cards (id_format, id_card)
                            VALUES (%(id_format)s, %(id_card)s);
                            """,
                            {"id_format": deck_format.id_format, "id_card": id_card}
                        )

                    # d) Cards to remove
                    cards_to_remove = old_banned_cards - new_banned_cards
                    for id_card in cards_to_remove:
                        cursor.execute(
                            """
                            DELETE FROM format_banned_cards
                            WHERE id_format = %(id_format)s AND id_card = %(id_card)s;
                            """,
                            {"id_format": deck_format.id_format, "id_card": id_card}
                        )

                    return True

        except Exception as e:
            logging.error(
                f"DAO Error updating format {getattr(deck_format, 'id_format', None)}: {e}",
                exc_info=True
            )
            return False
