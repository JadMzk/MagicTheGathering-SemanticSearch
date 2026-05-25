import pytest
from src.business_object.collection import Collection
from src.business_object.card import Card
from src.business_object.deck import Deck
from src.business_object.format import Format


@pytest.fixture
def cards_test():
    return [Card(id_card=1, card_name="Card1"),
            Card(id_card=2, card_name="Card2"),
            Card(id_card=3, card_name="Card3"),
            Card(id_card=1, card_name="Card1")]


class TestDeck():
    def test_deck_init_ok(self, cards_test):
        deck = Deck(cards=cards_test, deck_name="deck_test", id_format=1, id_user=2, id_deck=3)
        assert deck.deck_name == "deck_test"
        assert deck.id_format == 1
        assert deck.id_user == 2
        assert deck.id_deck == 3
        assert len(deck.cards) == 4

    def test_deck_init_error_invalid_types(self, cards_test):
        with pytest.raises(TypeError):
            Deck(cards=cards_test, deck_name=123, id_format=1, id_user=42)
        with pytest.raises(TypeError):
            Deck(cards=cards_test, deck_name="Deck_test", id_format="format 1", id_user=42)
        with pytest.raises(TypeError):
            Deck(cards=cards_test, deck_name="Deck_test", id_format=1, id_user="Github")
        with pytest.raises(TypeError):
            Deck(cards=cards_test, deck_name="Deck_test", id_format=1, id_user=42, id_deck="deck 1")

    def test_id_deck_setter_ok(self, cards_test):
        deck = Deck(cards=cards_test, deck_name="deck_test", id_format=1, id_user=2, id_deck=3)
        deck.id_deck = 1000
        assert deck.id_deck == 1000

    def test_id_deck_setter_error(self, cards_test):
        deck = Deck(cards=cards_test, deck_name="deck_test", id_format=1, id_user=2, id_deck=3)
        with pytest.raises(TypeError) as error:
            deck.id_deck = "deck 2"
        assert "The new deck ID must be an integer" in str(error.value)

    def test_deck_to_dict(self, cards_test):
        deck = Deck(cards=cards_test, deck_name="deck_test", id_format=1, id_user=2, id_deck=3)
        deck_dict = deck.deck_to_dict
        assert deck_dict[1] == 2
        assert deck_dict[2] == 1
        assert deck_dict[3] == 1

    def test_repr_ok(self, cards_test):
        deck = Deck(cards=cards_test, deck_name="deck_test", id_format=1, id_user=2, id_deck=3)
        assert repr(deck) == f"Deck(id_deck={deck.id_deck}, name='{deck.deck_name}', cards={len(deck.cards)})"

    def test_str_ok(self, cards_test):
        deck = Deck(cards=cards_test, deck_name="deck_test", id_format=1, id_user=2, id_deck=3)
        assert str(deck) == (
                            f"Deck: {deck.deck_name}\n"
                            f"Format: {deck.id_format}\n"
                            f"Number of cards: {len(deck.cards)}\n"
                            f"Deck ID: {deck.id_deck}"
                        )

    def test_str_no_name_ok(self, cards_test):
        deck = Deck(cards=cards_test, id_format=1, id_user=2, id_deck=3)
        assert str(deck) == (
                            f"Deck: Unnamed Deck\n"
                            f"Format: {deck.id_format}\n"
                            f"Number of cards: {len(deck.cards)}\n"
                            f"Deck ID: {deck.id_deck}"
                        )

    def test_str_no_deck_id_ok(self, cards_test):
        deck = Deck(cards=cards_test, deck_name="deck_test", id_format=1, id_user=2)
        assert str(deck) == (
                            f"Deck: {deck.deck_name}\n"
                            f"Format: {deck.id_format}\n"
                            f"Number of cards: {len(deck.cards)}\n"
                            f"Deck ID: N/A"
                        )

    def test_str_no_cards_ok(self, cards_test):
        deck = Deck(cards=[], deck_name="deck_test", id_format=1, id_user=2, id_deck=3)
        assert str(deck) == (
                            f"Deck: {deck.deck_name}\n"
                            f"Format: {deck.id_format}\n"
                            f"Number of cards: 0\n"
                            f"Deck ID: {deck.id_deck}"
                        )
