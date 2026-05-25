from src.business_object.card import Card
from typing import Optional


def build_card_from_id(cursor, card_id: int) -> Optional[Card]:
    """
    Helper function to build a Card object from its primary ID (id_card)
    by executing optimized JOIN queries to fetch all related types, supertypes,
    and subtypes.

    Parameters
    ----------
    cursor : database cursor
        The database cursor to execute queries.
    card_id : int
        The card's primary identifier (id_card).

    Returns
    -------
    Card or None
        A Card object with all related types, supertypes, and subtypes if found, otherwise None.
    """

    def get_safe_str(data: dict, key: str) -> str:
        """
        Convert a database value to a string safely.

        Parameters
        ----------
        data : dict
            Dictionary containing the database row data.
        key : str
            The key to retrieve from the dictionary.

        Returns
        -------
        str
            The value as a string, or an empty string if the value is None.
        """
        value = data.get(key)
        return str(value) if value is not None else ""

    # 1. Get card basic info
    cursor.execute(
        """
        SELECT id_card, id_card_magic, card_name, mana_cost, mana_value,
               text, power, toughness
        FROM cards
        WHERE id_card = %(id_card)s;
        """,
        {"id_card": card_id}
    )
    card_data = cursor.fetchone()
    if not card_data:
        return None

    id_card_magic = card_data["id_card_magic"]

    # 2. Get types
    cursor.execute(
        """
        SELECT t.type_name
        FROM card_types AS ct
        JOIN types AS t ON ct.id_type = t.id_type
        WHERE ct.id_card_magic = %(id_card_magic)s;
        """,
        {"id_card_magic": id_card_magic}
    )
    types = [r["type_name"] for r in cursor.fetchall()]

    # 3. Get supertypes
    cursor.execute(
        """
        SELECT s.supertype_name
        FROM card_supertypes AS cs
        JOIN supertypes AS s ON cs.id_supertype = s.id_supertype
        WHERE cs.id_card_magic = %(id_card_magic)s;
        """,
        {"id_card_magic": id_card_magic}
    )
    supertypes = [r["supertype_name"] for r in cursor.fetchall()]

    # 4. Get subtypes
    cursor.execute(
        """
        SELECT sub.subtype_name
        FROM card_subtypes AS cs
        JOIN subtypes AS sub ON cs.id_subtype = sub.id_subtype
        WHERE cs.id_card_magic = %(id_card_magic)s;
        """,
        {"id_card_magic": id_card_magic}
    )
    subtypes = [r["subtype_name"] for r in cursor.fetchall()]

    # 5. Build the Card object
    return Card(
        id_card=card_data["id_card"],
        id_card_magic=id_card_magic,
        card_name=get_safe_str(card_data, "card_name"),
        mana_cost=get_safe_str(card_data, "mana_cost"),
        mana_value=card_data.get("mana_value"),
        types=types,
        supertypes=supertypes,
        subtypes=subtypes,
        text=get_safe_str(card_data, "text"),
        power=get_safe_str(card_data, "power"),
        toughness=get_safe_str(card_data, "toughness"),
    )
