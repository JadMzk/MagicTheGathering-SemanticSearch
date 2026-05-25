"""Test implementation for the class Favorite."""

from src.business_object.favorite import Favorite
from src.business_object.card import Card


class TestFavorite:
    def test_repr_ok(self):
        favorite = Favorite([Card(card_name="Card1"), Card(card_name="Card2")])
        assert repr(favorite) == "<Favorite cards: Card1, Card2>"

    def test_repr_no_cards_ok(self):
        favorite = Favorite([])
        assert repr(favorite) == "<Favorite cards: no cards>"

    def test_str_no_cards_ok(self):
        favorite = Favorite([])
        assert str(favorite) == "The player didn't save favorites cards"

    def test_str_one_card_ok(self):
        favorite = Favorite([Card(card_name="Card1")])
        assert str(favorite) == "The favorite card saved by the player is: Card1"

    def test_str_multiples_cards_ok(self):
        favorite = Favorite([Card(card_name="Card1"), Card(card_name="Card2")])
        assert str(favorite) == "The favorite cards saved by the player are: Card1, Card2"
