"""Test implementation for the class Collection."""
import pytest
from src.business_object.collection import Collection
from src.business_object.card import Card


@pytest.fixture
def test_collection():
    cards = [Card(card_name="Card1"), Card(card_name="Card2"), Card(card_name="Card3")]
    collection = Collection(cards)
    return collection


class TestCollection:
    def test_init_ok(self):
        # GIVEN
        cards = [Card(card_name="Card1"), Card(card_name="Card2")]

        # WHEN
        collection_init = Collection(cards)

        # THEN
        assert isinstance(collection_init, Collection)
        assert all(isinstance(card, Card) for card in collection_init.cards)
        assert len(collection_init.cards) == 2
        assert collection_init.cards[0].card_name == "Card1"
        assert collection_init.cards[1].card_name == "Card2"

    def test_init_ok_empty_list(self):
        collection = Collection([])
        assert collection.cards == []

    def test_init_error_not_a_list(self):
        # GIVEN
        cards = "Card(card_name='Card1'), Card(card_name='Card2')"

        # WHEN / THEN
        with pytest.raises(TypeError) as exc_info:
            Collection(cards)

        assert str(exc_info.value) == "Collection should be a list of cards."

    def test_init_list_error_non_card_elements(self):
        # GIVEN
        cards = [Card(card_name="Card1"), "Card2"]

        # WHEN / THEN
        with pytest.raises(TypeError) as exc_info:
            Collection(cards)

        assert str(exc_info.value) == "Collection should be a list of cards."

    def test_addCard_ok(self, test_collection):
        # GIVEN
        new_card = Card(card_name="Card_to_add")

        # WHEN
        test_collection.add_card(new_card)

        # THEN
        assert new_card in test_collection.cards
        assert len(test_collection.cards) == 4

    def test_addCard_not_a_card(self, test_collection):
        new_card = "Not_a_card"
        with pytest.raises(TypeError) as exc_info:
            test_collection.add_card(new_card)
        assert str(exc_info.value) == "The card you are trying to add is not an object Card."

    def test_removeCard_ok(self, test_collection):
        # GIVEN
        card_to_rm = Card(card_name="Card3")

        # WHEN
        test_collection.remove_card(card_to_rm)

        # THEN
        assert card_to_rm not in test_collection.cards
        assert len(test_collection.cards) == 2

    def test_removeCard_error_card_not_in_collection(self, test_collection):
        # GIVEN
        card_to_rm = Card(card_name="Card_to_rm")
        # WHEN / THEN
        with pytest.raises(ValueError) as exc_info:
            test_collection.remove_card(card_to_rm)
        assert str(exc_info.value) == "The card you are trying to remove is not in Collection."

    def test_removeCard_same_name_different_id(self):
        card1 = Card(card_name="Card1", id_card=1)
        card2 = Card(card_name="Card1", id_card=2)
        collection = Collection([card1])
        with pytest.raises(ValueError) as exc_info:
            collection.remove_card(card2)
        assert str(exc_info.value) == "The card you are trying to remove is not in Collection."

    def test_len_ok(self, test_collection):
        assert len(test_collection) == 3
