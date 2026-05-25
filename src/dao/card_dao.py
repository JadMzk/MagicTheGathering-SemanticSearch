from typing import List, Optional, Any, Dict
from src.dao.db_connection import DBConnection
from src.utils.singleton import Singleton
from src.business_object.card import Card
import logging

allowed_card_parameters = {
    "id_card",
    "id_card_magic",
    "card_name",
    "mana_cost",
    "mana_value",
    "text",
    "power",
    "toughness",
}


class CardDAO(metaclass=Singleton):
    """
    Data Access Object (DAO) for managing Card objects.
    Communicates with the 'cards' table and linked tables ('card_embeddings',
    'card_types', 'card_supertypes', 'card_subtypes').
    """

    def __init__(self, db_connector=DBConnection()):
        self.db_connector = db_connector

    def _get_types_for_card(self, connection, id_card_magic: str) -> List[str]:
        """
        Retrieves all Type names linked to a specific card via id_card_magic.

        Parameters
        ----------
        connection : psycopg2.connection
            Active database connection.
        id_card_magic : str
            The Magic card identifier.

        Returns
        -------
        List[str]
            List of type names associated with the card.
        """
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT t.type_name
                FROM card_types AS ct
                JOIN types AS t ON ct.id_type = t.id_type
                WHERE ct.id_card_magic = %s
                """,
                (id_card_magic,),
            )
            rows = cursor.fetchall()
        return [r["type_name"] for r in rows] if rows else []

    def _get_supertypes_for_card(self, connection, id_card_magic: str) -> List[str]:
        """
        Retrieves all Supertype names linked to a specific card via id_card_magic.

        Parameters
        ----------
        connection : psycopg2.connection
            Active database connection.
        id_card_magic : str
            The Magic card identifier.

        Returns
        -------
        List[str]
            List of supertype names associated with the card.
        """
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT s.supertype_name
                FROM card_supertypes AS cs
                JOIN supertypes AS s ON cs.id_supertype = s.id_supertype
                WHERE cs.id_card_magic = %s
                """,
                (id_card_magic,),
            )
            rows = cursor.fetchall()
        return [r["supertype_name"] for r in rows] if rows else []

    def _get_subtypes_for_card(self, connection, id_card_magic: str) -> List[str]:
        """
        Retrieves all Subtype names linked to a specific card via id_card_magic.

        Parameters
        ----------
        connection : psycopg2.connection
            Active database connection.
        id_card_magic : str
            The Magic card identifier.

        Returns
        -------
        List[str]
            List of subtype names associated with the card.
        """
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT sub.subtype_name
                FROM card_subtypes AS cs
                JOIN subtypes AS sub ON cs.id_subtype = sub.id_subtype
                WHERE cs.id_card_magic = %s
                """,
                (id_card_magic,),
            )
            rows = cursor.fetchall()
        return [r["subtype_name"] for r in rows] if rows else []

    def _build_card_from_row(self, connection, row: Dict[str, Any]) -> Card:
        """
        Reconstructs a Card object from the 'cards' row data and linked tables.

        Parameters
        ----------
        connection : psycopg2.connection
            Active database connection.
        row : Dict[str, Any]
            Dictionary representing a row from the cards table.

        Returns
        -------
        Card
            A Card business object.
        """
        id_card_magic = row["id_card_magic"]

        types = self._get_types_for_card(connection, id_card_magic)
        supertypes = self._get_supertypes_for_card(connection, id_card_magic)
        subtypes = self._get_subtypes_for_card(connection, id_card_magic)

        def safe_str(val: Any) -> str:
            return "" if val is None else str(val)

        return Card(
            id_card=row["id_card"],
            id_card_magic=id_card_magic,
            card_name=safe_str(row["card_name"]),
            mana_cost=safe_str(row["mana_cost"]),
            mana_value=row["mana_value"],
            types=types,
            supertypes=supertypes,
            subtypes=subtypes,
            text=safe_str(row["text"]),
            power=safe_str(row["power"]),
            toughness=safe_str(row["toughness"]),
        )

    def get_by_parameter(self, parameter: str, value, nb_cards: int = 5) -> List["Card"]:
        """
        Retrieves cards based on a direct attribute search or a linked attribute search.

        Parameters
        ----------
        parameter : str
            The attribute name to search by (e.g., 'card_name', 'types', 'subtypes').
        value : str | int | List
            The value to match against the parameter.
        nb_cards : int, optional
            Maximum number of cards to return (default is 5).

        Returns
        -------
        List[Card]
            List of Card objects matching the search.
        """
        # Case 1: Direct attribute search (single table)
        if parameter in allowed_card_parameters:
            if parameter == "card_name":
                query = """
                SELECT *
                FROM cards
                WHERE LOWER(REPLACE(card_name, '"', '')) =
                      LOWER(REPLACE(%s, '"', ''))
                LIMIT %s
                """
                params = (value, nb_cards)
            else:
                query = f"""
                SELECT *
                FROM cards
                WHERE {parameter} = %s
                LIMIT %s
                """
                params = (value, nb_cards)
            with self.db_connector.connection as connection:
                with connection.cursor() as cursor:
                    cursor.execute(query, params)
                    rows = cursor.fetchall()

                cards: List[Card] = []
                for r in rows:
                    cards.append(self._build_card_from_row(connection, r))
            return cards

        # Case 2: Linked attribute search (many-to-many tables)

        if parameter == "types":
            return self._get_by_linked_name(
                link_table="card_types",
                link_fk="id_type",
                name_table="types",
                name_col="type_name",
                value=value,
                nb_cards=nb_cards
            )

        if parameter == "supertypes":
            return self._get_by_linked_name(
                link_table="card_supertypes",
                link_fk="id_supertype",
                name_table="supertypes",
                name_col="supertype_name",
                value=value,
                nb_cards=nb_cards
            )

        if parameter == "subtypes":
            return self._get_by_linked_name(
                link_table="card_subtypes",
                link_fk="id_subtype",
                name_table="subtypes",
                name_col="subtype_name",
                value=value,
                nb_cards=nb_cards
            )

        raise ValueError(f"Unsupported parameter: {parameter}")

    def _get_by_linked_name(
        self,
        link_table: str,
        link_fk: str,
        name_table: str,
        name_col: str,
        value,
        nb_cards: int = 5
    ) -> List["Card"]:
        """
        Retrieves cards via a link table and a name table (e.g., card_subtypes + subtypes).
        If `value` is a list, returns cards that possess AT LEAST one of the requested names.

        Parameters
        ----------
        link_table : str
            Name of the linking table (e.g., 'card_types').
        link_fk : str
            Foreign key column in the link table (e.g., 'id_type').
        name_table : str
            Name of the reference table (e.g., 'types').
        name_col : str
            Column name containing the searchable value (e.g., 'type_name').
        value : str | List[str]
            The value(s) to match. If a list, returns cards matching any of the values.
        nb_cards : int, optional
            Maximum number of cards to return (default is 5).

        Returns
        -------
        List[Card]
            List of Card objects matching at least one of the requested values.
        """
        with self.db_connector.connection as connection:
            with connection.cursor() as cursor:

                if isinstance(value, list):
                    placeholders = ", ".join(["%s"] * len(value))
                    query = f"""
                        SELECT DISTINCT c.*
                        FROM cards AS c
                        JOIN {link_table} AS l ON c.id_card_magic = l.id_card_magic
                        JOIN {name_table} AS n ON l.{link_fk} = n.{link_fk}
                        WHERE n.{name_col} IN ({placeholders})
                        LIMIT %s
                    """
                    params = tuple(value) + (nb_cards,)

                else:
                    query = f"""
                        SELECT DISTINCT c.*
                        FROM cards AS c
                        JOIN {link_table} AS l ON c.id_card_magic = l.id_card_magic
                        JOIN {name_table} AS n ON l.{link_fk} = n.{link_fk}
                        WHERE n.{name_col} = %s
                        LIMIT %s
                    """
                    params = (value, nb_cards)

                cursor.execute(query, params)
                rows = cursor.fetchall()

            cards: List[Card] = []
            for r in rows:
                cards.append(self._build_card_from_row(connection, r))
            return cards

    def get_max_id(self) -> Optional[int]:
        """
        Retrieves the maximum 'id_card' value from the database.

        Returns
        -------
        Optional[int]
            The maximum ID on the cards table, or None if the table is empty.
        """
        with self.db_connector.connection as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT max(id_card) AS max_id
                    FROM cards
                    """
                )
                res = cursor.fetchone()

        if not res or res["max_id"] is None:
            return None
        return res["max_id"]

    def get_random_card_sample(self, sample_size: int = 500) -> List[Card]:
        """
        Retrieves a random sample of cards from the database.

        Parameters
        ----------
        sample_size : int, optional
            The maximum number of cards to include in the sample (default is 500).

        Returns
        -------
        List[Card]
            A list of randomly selected Card objects.
        """
        if not isinstance(sample_size, int) or sample_size <= 0:
            logging.error(f"Invalid sample_size provided: {sample_size}. Defaulting to 500.")
            sample_size = 500

        try:
            with self.db_connector.connection as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        SELECT id_card, id_card_magic, card_name, mana_cost, mana_value,
                               text, power, toughness
                        FROM cards
                        ORDER BY RANDOM()
                        LIMIT %(size)s;
                        """,
                        {"size": sample_size},
                    )
                    rows = cursor.fetchall()

            return [self._build_card_from_row(connection, row) for row in rows]

        except Exception as e:
            logging.error(f"DAO Error in get_random_card_sample: {e}")
            return []

    def insert_card(self, card: Card) -> int:
        """
        Insert a Card into the database.

        Parameters
        ----------
        card : Card
            The Card object to insert.

        Returns
        -------
        int
            The generated id_card.
        """
        try:
            with self.db_connector.connection as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        INSERT INTO cards (id_card_magic, card_name, mana_cost, mana_value,
                                           text, power, toughness)
                        VALUES (%(id_card_magic)s, %(card_name)s, %(mana_cost)s,
                                %(mana_value)s, %(text)s, %(power)s, %(toughness)s)
                        RETURNING id_card;
                        """,
                        {
                            "id_card_magic": card.id_card_magic,
                            "card_name": card.card_name,
                            "mana_cost": card.mana_cost,
                            "mana_value": card.mana_value,
                            "text": card.text,
                            "power": card.power,
                            "toughness": card.toughness,
                        },
                    )
                    resp = cursor.fetchone()
                    # id_card = resp["id_card"]
                    id_card_magic = card.id_card_magic

                    # Types
                    for card_type in card.types:
                        cursor.execute(
                            """
                            SELECT id_type
                            FROM types
                            WHERE type_name = %(type_name)s
                            """,
                            {"type_name": card_type},
                        )
                        res = cursor.fetchone()
                        if res:
                            cursor.execute(
                                """
                                INSERT INTO card_types (id_card_magic, id_type)
                                VALUES (%(id_card_magic)s, %(id_type)s)
                                """,
                                {
                                    "id_card_magic": id_card_magic,
                                    "id_type": res["id_type"],
                                },
                            )

                    # Subtypes
                    for card_subtype in card.subtypes:
                        cursor.execute(
                            """
                            SELECT id_subtype
                            FROM subtypes
                            WHERE subtype_name = %(subtype_name)s
                            """,
                            {"subtype_name": card_subtype},
                        )
                        res = cursor.fetchone()
                        if res:
                            cursor.execute(
                                """
                                INSERT INTO card_subtypes (id_card_magic, id_subtype)
                                VALUES (%(id_card_magic)s, %(id_subtype)s)
                                """,
                                {
                                    "id_card_magic": id_card_magic,
                                    "id_subtype": res["id_subtype"],
                                },
                            )

                    # Supertypes
                    for card_supertype in card.supertypes:
                        cursor.execute(
                            """
                            SELECT id_supertype
                            FROM supertypes
                            WHERE supertype_name = %(supertype_name)s
                            """,
                            {"supertype_name": card_supertype},
                        )
                        res = cursor.fetchone()
                        if res:
                            cursor.execute(
                                """
                                INSERT INTO card_supertypes (id_card_magic, id_supertype)
                                VALUES (%(id_card_magic)s, %(id_supertype)s)
                                """,
                                {
                                    "id_card_magic": id_card_magic,
                                    "id_supertype": res["id_supertype"],
                                },
                            )

            if resp and "id_card" in resp:
                card._id_card = resp["id_card"]
                return card._id_card

            raise RuntimeError("insert_card: database did not return an id_card.")

        except Exception as e:
            logging.error(f"DAO Error in insert_card for {card.card_name}: {e}")
            raise

    def delete_card(self, id_card: int) -> bool:
        """
        Delete a card by its internal database ID.

        Note: Assumes CASCADE DELETE is set up in the database to automatically
        delete associated entries in card_types, card_subtypes, etc.

        Parameters
        ----------
        id_card : int
            The unique internal database ID of the card.

        Returns
        -------
        bool
            True if the card was successfully deleted, False otherwise.
        """
        sql_query = """
            DELETE FROM cards
            WHERE id_card = %(id_card)s;
        """

        try:
            with self.db_connector.connection as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        sql_query,
                        {"id_card": id_card},
                    )
                    return cursor.rowcount > 0

        except Exception as e:
            logging.error(f"Error executing delete_card for ID {id_card}: {e}")
            return False

    def find_by_embedding(
        self,
        vector: list[float],
        nb_neighbours: int = 5,
        embedding_type: str = "general",
    ) -> List[Card]:
        """
        Find the top-k nearest neighbor cards using pgvector cosine similarity.

        Parameters
        ---------
        vector : list[float]
            The embedding vector of the query.
        nb_neighbours : int, optional
            Number of nearest neighbors to return (default is 5).
        embedding_type : str, optional
            The type of embedding to search against (default is 'general').

        Returns
        -------
        List[Card]
            A list of the most similar Card objects ordered by similarity.
        """
        try:
            with self.db_connector.connection as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        SELECT c.*
                        FROM card_embeddings ce
                        JOIN cards c ON c.card_name = ce.card_name
                        WHERE ce.embedding_type = %s
                        ORDER BY ce.vector <=> %s::vector ASC
                        LIMIT %s
                        """,
                        (embedding_type, vector, nb_neighbours),
                    )
                    rows = cursor.fetchall()

                cards: List[Card] = []
                for row in rows:
                    card = self._build_card_from_row(connection, row)
                    cards.append(card)

            return cards

        except Exception as e:
            logging.error(f"Error in find_by_embedding: {e}")
            return []

    def get_url(self, id_magic_card: str) -> Optional[str]:
        """
        Retrieve the image URL of a card using its Magic card ID.

        Parameters
        ----------
        id_magic_card : str
            The unique Magic ID of the card.

        Returns
        -------
        Optional[str]
            The URL of the card image, or None if not found.
        """
        with self.db_connector.connection as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT id_card_magic, MIN(url_image) AS url_image
                    FROM card_images AS c
                    WHERE id_card_magic = %(id_magic_card)s
                    GROUP BY id_card_magic
                    """,
                    {"id_magic_card": id_magic_card},
                )
                res = cursor.fetchone()

        if res:
            return res["url_image"]
        else:
            return None

    def get_cards_by_ids(self, ids: list[int]) -> Dict[int, Card]:
        """
        Retrieves a list of Card BO objects based on their internal database IDs.

        Parameters
        ----------
        ids : list[int]
            List of card IDs to retrieve.

        Returns
        -------
        Dict[int, Card]
            Dictionary mapping each id_card to its corresponding Card object.
        """
        if not ids:
            return {}

        sql_query = """
            SELECT *
            FROM cards
            WHERE id_card = ANY(%(card_ids)s);
            """

        cards_map: Dict[int, Card] = {}
        try:
            with self.db_connector.connection as connection:
                with connection.cursor() as cursor:
                    cursor.execute(sql_query, {"card_ids": ids})
                    rows = cursor.fetchall()

                    for row in rows:
                        card_bo = self._build_card_from_row(connection, row)
                        cards_map[card_bo.id_card] = card_bo

        except Exception as e:
            logging.error(f"Error fetching cards by IDs: {e}")

        return cards_map
