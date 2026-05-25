"""Test implementation for the class Format."""
import pytest
from src.business_object.format import Format
from src.business_object.card import Card


class TestFormat():
    def test_init_default_values(self):
        # WHEN
        format_default = Format(format_name="Default_format")
        # THEN
        assert format_default.id_format is None
        assert format_default.min_size == 1
        assert format_default.max_size == 100
        assert format_default.max_copies == 100
        assert format_default.banned_cards == []

    def test_init_ok(self):
        # GIVEN
        id = 1
        name = "Standard"
        min_size = 2
        max_size = 6
        max_copies = 4
        banned_cards = [Card(card_name="Card1"), Card(card_name="Card2"), Card(card_name="Card3")]

        # WHEN
        test_format = Format(id_format=id, format_name=name, min_size=min_size, max_size=max_size,
                             max_copies=max_copies, banned_cards=banned_cards)

        # THEN
        assert test_format.id_format == id
        assert test_format.format_name == name
        assert test_format.min_size == min_size
        assert test_format.max_size == max_size
        assert test_format.max_copies == max_copies
        assert test_format.banned_cards == banned_cards

    def test_init_error_id_format_not_int_or_none(self):
        with pytest.raises(TypeError) as exc_info:
            Format(format_name="Invalid", id_format="1")
        assert str(exc_info.value) == "The id of the format must be an int or None."

    def test_init_error_name_not_str(self):
        with pytest.raises(TypeError) as exc_info:
            Format(format_name=1)
        assert str(exc_info.value) == "The name of the format is not a string."

    def test_init_error_min_size_not_int(self):
        with pytest.raises(TypeError) as exc_info:
            Format(format_name="Invalid", min_size="2")
        assert str(exc_info.value) == "The min_size argument of the format is not an integer."

    def test_init_error_max_size_not_int(self):
        with pytest.raises(TypeError) as exc_info:
            Format(format_name="Invalid", max_size={2})
        assert str(exc_info.value) == "The max_size argument of the format is not an integer."

    def test_init_error_max_copies_not_int(self):
        with pytest.raises(TypeError) as exc_info:
            Format(format_name="Invalid", max_copies="deux")
        assert str(exc_info.value) == ("The max_copies argument of the format "
                                       "is not an integer.")

    def test_init_error_banned_cards_not_list(self):
        with pytest.raises(TypeError) as exc_info:
            Format(format_name="Invalid", banned_cards="Card1")
        assert str(exc_info.value) == ("The list of banned cards of the format "
                                       "is not a list of cards.")

    def test_init_error_banned_cards_not_list_cards(self):
        with pytest.raises(TypeError) as exc_info:
            Format(format_name="Invalid", banned_cards=["Card1", {6}])
        assert str(exc_info.value) == ("The list of banned cards of the format "
                                       "is not a list of cards.")

    def test_init_error_min_size_0(self):
        with pytest.raises(ValueError) as exc_info:
            Format(format_name="Invalid", min_size=0)
        assert str(exc_info.value) == "The minimum size of the format should be at least 1."

    def test_init_error_min_greater_than_max(self):
        with pytest.raises(ValueError) as exc_info:
            Format(format_name="Invalid", min_size=6, max_size=2, max_copies=4)
        assert str(exc_info.value) == (
            "The minimum number of cards required cannot be greater "
            "than the maximum."
        )

    def test_init_error_max_copies_greater_than_max(self):
        with pytest.raises(ValueError) as exc_info:
            Format(format_name="Invalid", min_size=2, max_size=4, max_copies=6)
        assert str(exc_info.value) == (
            "The maximum number of copies required cannot be greater "
            "than the maximum number of cards."
        )

    def test_repr_ok(self):
        format_repr = Format(id_format=20, format_name="Valid", max_copies=10)

        result_repr = repr(format_repr)

        assert result_repr == "<Format: Valid | id: 20 | min: 1 | max: 100 | copies: 10 >"

    def test_str_ok(self):
        list_banned_cards = [Card(card_name="Card1"), Card(card_name="Card2")]
        format_str = Format(format_name="Valid", min_size=2, banned_cards=list_banned_cards)

        result_str = str(format_str)

        assert result_str == (
            "Format 'Valid' allows between 2 "
            "and 100 cards. "
            "Up to 100 copies per card are allowed, "
            "and 2 cards are banned : Card1, Card2"
            )
