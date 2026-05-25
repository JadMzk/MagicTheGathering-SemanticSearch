"""Test implementation for the class Card."""

import pytest
from src.business_object.card import Card


class TestCard:
    def test_init_default_values(self):
        # WHEN
        card_default = Card()
        # THEN
        assert card_default.id_card is None
        assert isinstance(card_default.id_card_magic, str)
        assert card_default.card_name == ""
        assert card_default.mana_cost == "unknown"
        assert card_default.mana_value is None
        assert card_default.types == []
        assert card_default.supertypes == []
        assert card_default.subtypes == []
        assert card_default.text == ""
        assert card_default.power == ""
        assert card_default.toughness == ""

    def test_init_ok(self):
        # GIVEN
        id_card = 0
        id_card_magic = ""
        card_name = "Card_init"
        mana_cost = "{2}{R}{R}{G}{G}"
        mana_value = 21
        types = ["Plane"]
        supertypes = ["Snow", "Basic"]
        subtypes = ["Kandoka", "The Dalek Asylum", "Zendikar"]
        text = "description"
        power = "12"
        toughness = "4"

        # WHEN
        card_test_init = Card(
            id_card=id_card,
            id_card_magic=id_card_magic,
            card_name=card_name,
            mana_cost=mana_cost,
            mana_value=mana_value,
            types=types,
            supertypes=supertypes,
            subtypes=subtypes,
            text=text,
            power=power,
            toughness=toughness
        )

        # THEN
        assert isinstance(card_test_init.id_card, int)
        assert isinstance(card_test_init.id_card_magic, str)
        assert isinstance(card_test_init.card_name, str)
        assert isinstance(card_test_init.mana_cost, str)
        assert isinstance(card_test_init.mana_value, int)

        assert isinstance(card_test_init.supertypes, list)
        assert all(isinstance(s, str) for s in card_test_init.supertypes)
        assert isinstance(card_test_init.subtypes, list)
        assert all(isinstance(s, str) for s in card_test_init.subtypes)
        assert isinstance(card_test_init.types, list)
        assert all(isinstance(s, str) for s in card_test_init.types)

        assert isinstance(card_test_init.text, str)
        assert isinstance(card_test_init.power, str)
        assert isinstance(card_test_init.toughness, str)

    def test_init_error_id_card(self):
        with pytest.raises(TypeError) as exc_info:
            Card(id_card="3")
        assert str(exc_info.value) == "id_card must be an integer."

    def test_init_error_id_card_magic(self):
        with pytest.raises(TypeError) as exc_info:
            Card(id_card_magic=3)
        assert str(exc_info.value) == "id_card_magic must be a string."

    def test_init_error_card_name(self):
        with pytest.raises(TypeError) as exc_info:
            Card(card_name=123)
        assert str(exc_info.value) == "card_name must be a string."

    def test_init_error_mana_cost(self):
        with pytest.raises(TypeError) as exc_info:
            Card(mana_cost=12)
        assert str(exc_info.value) == "mana_cost must be a string."

    def test_init_error_mana_value(self):
        with pytest.raises(TypeError) as exc_info:
            Card(mana_value="str")
        assert str(exc_info.value) == "mana_value must be an integer."

    def test_init_error_supertypes_not_a_list(self):
        with pytest.raises(TypeError) as exc_info:
            Card(supertypes="Legendary")
        assert str(exc_info.value) == "supertypes must be a list of strings."

    def test_init_error_types_not_a_list(self):
        with pytest.raises(TypeError) as exc_info:
            Card(types="Creature")
        assert str(exc_info.value) == "types must be a list of strings."

    def test_init_error_subtypes_not_a_list(self):
        with pytest.raises(TypeError) as exc_info:
            Card(subtypes="Aetherborn")
        assert str(exc_info.value) == "subtypes must be a list of strings."

    def test_init_error_supertypes_list_not_str(self):
        with pytest.raises(TypeError) as exc_info:
            Card(supertypes=[4])
        assert str(exc_info.value) == "All elements of supertypes must be strings."

    def test_init_error_types_list_not_str_(self):
        with pytest.raises(TypeError) as exc_info:
            Card(types=[1, 2])
        assert str(exc_info.value) == "All elements of types must be strings."

    def test_init_error_subtypes_list_not_str_(self):
        with pytest.raises(TypeError) as exc_info:
            Card(subtypes=[True, 42])
        assert str(exc_info.value) == "All elements of subtypes must be strings."

    def test_init_error_supertypes_invalid(self):
        with pytest.raises(ValueError) as exc_info:
            Card(supertypes=["Supertypes"])
        assert str(exc_info.value) == "This supertype is not valid."

    def test_init_error_types_invalid(self):
        with pytest.raises(ValueError) as exc_info:
            Card(types=["Types"])
        assert str(exc_info.value) == "This type is not valid."

    def test_init_error_subtypes_wo_type(self):
        with pytest.raises(ValueError) as exc_info:
            Card(subtypes=["Subtypes"])
        assert str(exc_info.value) == "A card cannot have subtypes without types."

    def test_init_error_subtypes_invalid_for_types(self):
        with pytest.raises(ValueError) as exc_info:
            Card(types=["Enchantment", "Creature"], subtypes=["Subtypes"])
        assert str(exc_info.value) == (
            "The subtype 'Subtypes' is not valid for the given types ['Enchantment', 'Creature'].")

    def test_init_error_text(self):
        with pytest.raises(TypeError) as exc_info:
            Card(text=123)
        assert str(exc_info.value) == "text must be a string."

    def test_init_error_power(self):
        with pytest.raises(TypeError) as exc_info:
            Card(power=12)
        assert str(exc_info.value) == "power must be a string."

    def test_init_error_toughness(self):
        with pytest.raises(TypeError) as exc_info:
            Card(toughness=12)
        assert str(exc_info.value) == "toughness must be a string."

    def test_to_dict_ok(self):
        card_test = Card(id_card=0, id_card_magic="", card_name="Card_init",
                         mana_cost="{2}{R}{R}{G}{G}", mana_value=21, types=["Plane"],
                         supertypes=["Snow", "Basic"],
                         subtypes=["Kandoka", "The Dalek Asylum", "Zendikar"],
                         text="description", power="12", toughness="4")

        assert card_test.to_dict() == {
            "card_name": card_test._card_name,
            "mana_cost": card_test._mana_cost,
            "mana_value": card_test._mana_value,
            "supertypes": card_test._supertypes,
            "subtypes": card_test._subtypes,
            "types": card_test._types,
            "text": card_test._text,
            "power": card_test._power,
            "toughness": card_test._toughness,
            "id_card": card_test._id_card,
            "id_card_magic": card_test._id_card_magic}

    def test_eq_ok(self):
        card = Card(id_card=1)
        card_bis = Card(id_card=1)

        assert card == card_bis

    def test_eq_not_the_same_card(self):
        card1 = Card(id_card=1)
        card2 = Card(id_card=2)
        assert card1 != card2

    def test_eq_not_a_card(self):
        card = Card(id_card=1)
        not_a_card = "Card(id_card_magic=2)"
        assert card != not_a_card

    def test_hash_ok_same_id(self):
        card1 = Card(id_card=42, card_name="Card1",
                     mana_cost="", mana_value=0, types=["Creature"])
        card1bis = Card(id_card=42, card_name="Card1",
                        mana_cost="", mana_value=0, types=["Creature"])

        assert hash(card1) == hash(42)
        assert hash(card1) == hash(card1bis)

    def test_hash_ok_diff_card(self):
        card1 = Card(id_card=42, card_name="Card1",
                     mana_cost="", mana_value=0, types=["Creature"])
        card2 = Card(id_card=138, card_name="Card2",
                     mana_cost="", mana_value=0, types=["Planeswalker"])

        assert hash(card1) == hash(42)
        assert hash(card2) == hash(138)
        assert hash(card1) != hash(card2)

    def test_repr_ok(self):
        card_to_repr = Card(
            card_name="Card_to_repr",
            mana_cost="{1}{W}",
            types=["Enchantment"])

        result_repr = repr(card_to_repr)

        assert result_repr == "<Card: Card_to_repr | Types: ['Enchantment'] | Mana: {1}{W}>"

    def test_str(self):
        # GIVEN
        card_to_str = Card(
            id_card=1,
            id_card_magic="3",
            card_name="Card_to_str",
            mana_cost="{1}{W}",
            mana_value=21,
            types=["Enchantment"],
            subtypes=["Human", "Leviathan"],
            text="The card is named Card_to_str... ",
            toughness="4")
        # WHEN
        result_str = str(card_to_str)
        # THEN
        assert result_str == (
            "The name of the card is Card_to_str. "
            "The id_card of the card is 1. "
            "The id_card_magic of the card is 3. "
            "The mana cost of the card is {1}{W}. "
            "The mana value of the card is 21. "
            "The type(s) of the card is/are ['Enchantment']. "
            "The supertype(s) of the card is/are unknown. "
            "The subtype(s) of the card is/are ['Human', 'Leviathan']. "
            "The description of the card is The card is named Card_to_str... . "
            "The power of the card is unknown. "
            "The toughness of the card is 4. ")
