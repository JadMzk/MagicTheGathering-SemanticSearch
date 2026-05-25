from typing import Optional, List
from src.business_object.card_utility.card_utility import (
    dic_link_types_subtypes,
    valid_supertypes)
import uuid


class Card:
    """
    Represents a Magic: The Gathering card Business Object (BO).

    This class stores the main card attributes and performs basic validation,
    including type/subtype consistency based on Magic: The Gathering rules.

    Parameters
    ----------
    id_card : int, optional
        Internal database identifier for the card. Defaults to None.
    id_card_magic : str, optional
        Official Magic card identifier (e.g., Scryfall ID). Defaults to None.
    card_name : str
        Name of the card. Defaults to "".
    mana_cost : str
        Mana cost (e.g. "{2}{R}{G}"). Defaults to "unknown".
    text : str
        Rules text or card description. Defaults to "".
    power : str
        Creature power value. Empty string if not applicable.
    toughness : str
        Creature toughness value. Empty string if not applicable.
    mana_value : int, optional
        Converted mana cost (CMC). Defaults to None.
    types : list of str, optional
        Card types (e.g. ["Creature", "Artifact"]). Defaults to None
        (internally converted to an empty list).
    supertypes : list of str, optional
        Supertypes (e.g. ["Legendary"]). Defaults to None
        (internally converted to an empty list).
    subtypes : list of str, optional
        Subtypes (e.g. ["Elf", "Warrior"]). Defaults to None
        (internally converted to an empty list).
    """
    def __init__(
        self,
        id_card: Optional[int] = None,
        id_card_magic: Optional[str] = None,
        card_name: str = "",
        mana_cost: str = "unknown",
        text: str = "",
        power: str = "",
        toughness: str = "",
        mana_value: Optional[int] = None,
        types: List[str] = None,
        supertypes: List[str] = None,
        subtypes: List[str] = None

    ):
        if id_card is not None and not isinstance(id_card, int):
            raise TypeError("id_card must be an integer.")
        if id_card_magic is not None and not isinstance(id_card_magic, str):
            raise TypeError("id_card_magic must be a string.")
        if not isinstance(card_name, str):
            raise TypeError("card_name must be a string.")
        if not isinstance(mana_cost, str):
            raise TypeError("mana_cost must be a string.")
        if mana_value is not None and not isinstance(mana_value, int):
            raise TypeError("mana_value must be an integer.")

        types = types or []
        supertypes = supertypes or []
        subtypes = subtypes or []

        for name, lst in [("types", types), ("supertypes", supertypes), ("subtypes", subtypes)]:
            if lst is not None:
                if not isinstance(lst, list):
                    raise TypeError(f"{name} must be a list of strings.")
                if not all(isinstance(x, str) for x in lst):
                    raise TypeError(f"All elements of {name} must be strings.")

        if not isinstance(text, str):
            raise TypeError("text must be a string.")
        if not isinstance(power, str):
            raise TypeError("power must be a string.")
        if not isinstance(toughness, str):
            raise TypeError("toughness must be a string.")

        for s in supertypes:
            if s not in valid_supertypes:
                raise ValueError("This supertype is not valid.")

        if subtypes and not types:
            raise ValueError("A card cannot have subtypes without types.")

        for t in types:
            if t not in dic_link_types_subtypes:
                raise ValueError("This type is not valid.")

        if subtypes:
            for s in subtypes:
                if not any(
                    s in dic_link_types_subtypes.get(t, [])
                    for t in types
                ):
                    raise ValueError(f"The subtype '{s}' is not valid for the given types {types}.")

        self._id_card = id_card
        if id_card_magic is None:
            id_card_magic = str(uuid.uuid4())
        self._id_card_magic = id_card_magic
        self._card_name = card_name
        self._mana_cost = mana_cost
        self._mana_value = mana_value
        self._types = types
        self._supertypes = supertypes
        self._subtypes = subtypes
        self._text = text
        self._power = power
        self._toughness = toughness

    def to_dict(self):
        """Returns a dictionary representation of the card.

        Returns
        -------
        dict
            A dictionary containing all attributes of the card.
        """
        return {
            "card_name": self._card_name,
            "mana_cost": self._mana_cost,
            "mana_value": self._mana_value,
            "supertypes": self._supertypes,
            "subtypes": self._subtypes,
            "types": self._types,
            "text": self._text,
            "power": self._power,
            "toughness": self._toughness,
            "id_card": self._id_card,
            "id_card_magic": self._id_card_magic
        }

    def __eq__(self, other):
        """Checks equality based on card ID and name."""
        if not isinstance(other, Card):
            return False
        return (self._id_card == other._id_card and
                self._card_name == other.card_name)

    def __hash__(self):
        """Allows Card objects to be used as dictionary keys (unique hash by database ID)."""
        return hash(self._id_card)

    def __repr__(self):
        return f"<Card: {self.card_name} | Types: {self.types} | Mana: {self.mana_cost}>"

    def __str__(self):
        id_card = self.id_card if self.id_card is not None else "unknown"
        mana_value = self.mana_value if self.mana_value is not None else "unknown"

        power = self.power if self.power != "" else "unknown"
        toughness = self.toughness if self.toughness != "" else "unknown"
        supertypes = self.supertypes if self.supertypes != [] else "unknown"
        subtypes = self.subtypes if self.subtypes != [] else "unknown"
        types = self.types if self.types != [] else "unknown"
        text = self.text if self.text != "" else "unknown"

        return (f"The name of the card is {self.card_name}. "
                f"The id_card of the card is {id_card}. "
                f"The id_card_magic of the card is {self.id_card_magic}. "
                f"The mana cost of the card is {self.mana_cost}. "
                f"The mana value of the card is {mana_value}. "
                f"The type(s) of the card is/are {types}. "
                f"The supertype(s) of the card is/are {supertypes}. "
                f"The subtype(s) of the card is/are {subtypes}. "
                f"The description of the card is {text}. "
                f"The power of the card is {power}. "
                f"The toughness of the card is {toughness}. ")

    @property
    def id_card_magic(self):
        return self._id_card_magic

    @property
    def id_card(self):
        return self._id_card

    @property
    def card_name(self):
        return self._card_name

    @property
    def mana_cost(self):
        return self._mana_cost

    @property
    def mana_value(self):
        return self._mana_value

    @property
    def supertypes(self):
        return self._supertypes

    @property
    def subtypes(self):
        return self._subtypes

    @property
    def types(self):
        return self._types

    @property
    def text(self):
        return self._text

    @property
    def power(self):
        return self._power

    @property
    def toughness(self):
        return self._toughness
