"""Test implementation for the class DeckService."""
import pytest
from unittest.mock import MagicMock
from src.service.deck_service import DeckService
from src.business_object.deck import Deck
from src.business_object.card import Card
from src.business_object.format import Format
from src.business_object.favorite import Favorite


@pytest.fixture
def service_test():
    deck_dao = MagicMock()
    format_dao = MagicMock()
    card_dao = MagicMock()
    favorite_dao = MagicMock()
    service = DeckService(deck_dao, format_dao, card_dao, favorite_dao)
    return service, deck_dao, format_dao, card_dao, favorite_dao


class TestDeckService():
    class TestValidateDeck:
        def test_validate_deck_ok(self, service_test):
            service, _, format_dao, *_ = service_test
            card = Card(id_card=1)
            format_dao.get_format_by_id.return_value = Format(
                id_format=1,
                format_name="Standard",
                min_size=1,
                max_size=6,
                max_copies=4,
                banned_cards=[Card(card_name="Card1")]
            )
            deck = Deck(cards=[card], deck_name="Test_ok", id_format=1, id_user=10)
            assert service.validate_deck(deck) is True

        def test_validate_deck_wrong_type(self, service_test):
            service, *_ = service_test
            deck = "not a deck"
            with pytest.raises(TypeError) as exc_info:
                service.validate_deck(deck)
            assert str(exc_info.value) == "Input must be a Deck instance."

        def test_validate_deck_format_not_found(self, service_test):
            service, _, format_dao, *_ = service_test
            card = Card(id_card=1)
            format_dao.get_format_by_id.return_value = None
            deck = Deck(cards=[card], deck_name="Test_ok", id_format=2, id_user=10)
            with pytest.raises(ValueError) as exc_info:
                service.validate_deck(deck)
            assert str(exc_info.value) == "Format with ID 2 not found."

        def test_validate_invalid_length(self, service_test):
            service, _, format_dao, *_ = service_test
            card = Card(id_card=1)
            format_dao.get_format_by_id.return_value = Format(
                id_format=1,
                format_name="Standard",
                min_size=2,
                max_size=6,
                max_copies=4,
                banned_cards=[])
            deck = Deck(cards=[card], deck_name="Test_ok", id_format=2, id_user=10)
            with pytest.raises(ValueError) as exc_info:
                service.validate_deck(deck)
            assert str(exc_info.value) == (
                "Validation failed: Deck size 1 is outside"
                " the bounds [2, 6]."
                )

        def test_validate_banned_card(self, service_test):
            service, _, format_dao, *_ = service_test
            card = Card(id_card=12)
            format_dao.get_format_by_id.return_value = Format(
                id_format=1,
                format_name="Standard",
                min_size=1,
                max_size=6,
                max_copies=4,
                banned_cards=[Card(id_card=12, card_name="Card1")])
            deck = Deck(cards=[card], deck_name="Test_ok", id_format=2, id_user=10)
            with pytest.raises(ValueError) as exc_info:
                service.validate_deck(deck)
            assert str(exc_info.value) == ("Validation failed: Card ID 12 is banned.")

        def test_validate_invalid_number_copies(self, service_test):
            service, _, format_dao, *_ = service_test
            card = Card(id_card=12)
            format_dao.get_format_by_id.return_value = Format(
                id_format=1,
                format_name="Standard",
                min_size=2,
                max_size=6,
                max_copies=1,
                banned_cards=[Card(id_card=1, card_name="Card1")])
            deck = Deck(cards=[card, card], deck_name="Test_ok", id_format=2, id_user=10)
            with pytest.raises(ValueError) as exc_info:
                service.validate_deck(deck)
            assert str(exc_info.value) == ("Validation failed: Card ID 12 has 2 copies, "
                                           "exceeding limit of 1.")

    class TestSubmitDeck:
        def test_submit_new_deck_ok(self, service_test):
            service, deck_dao, format_dao, card_dao, _ = service_test

            card1 = Card(id_card=1, card_name="Card1")
            card2 = Card(id_card=2, card_name="Card2")

            card_dao.get_by_parameter.side_effect = [
                [card1],
                [card1],
                [card2]
            ]

            format_dao.get_format_by_id.return_value = Format(
                id_format=1,
                format_name="Standard",
                min_size=1,
                max_size=10,
                max_copies=4,
                banned_cards=[]
            )

            deck_dao.insert_deck.return_value = 42

            deck_test_ok = service.submit_new_deck(
                id_format=1,
                id_user=10,
                deck_name="Deck_test_ok",
                card_ids=[1, 1, 2]
            )

            assert deck_test_ok.deck_name == "Deck_test_ok"
            assert deck_test_ok.id_format == 1
            assert deck_test_ok.id_user == 10
            assert len(deck_test_ok.cards) == 3
            assert deck_test_ok.id_deck == 42

        def test_submit_new_deck_empty_card_ids(self, service_test):
            service, *_ = service_test

            with pytest.raises(ValueError) as exc_info:
                service.submit_new_deck(
                    id_format=1,
                    id_user=10,
                    deck_name="Deck_test_empty",
                    card_ids=[]
                )
            assert str(exc_info.value) == "Cannot create a deck without cards."

        def test_submit_new_deck_invalid_card_id(self, service_test):
            service, _, _, card_dao, _ = service_test

            card_dao.get_by_parameter.return_value = []

            with pytest.raises(ValueError) as exc_info:
                service.submit_new_deck(
                    id_format=1,
                    id_user=10,
                    deck_name="Deck_test_error",
                    card_ids=[3]
                )
            assert str(exc_info.value) == "Card ID 3 is invalid or not found in the database."

    class TestInsertDeck:
        def test_insert_deck_ok(self, service_test):
            service, deck_dao, format_dao, *_ = service_test

            card = Card(id_card=1)
            format_dao.get_format_by_id.return_value = Format(
                id_format=1,
                format_name="Standard",
                min_size=1,
                max_size=10,
                max_copies=4,
                banned_cards=[]
            )
            deck_dao.insert_deck.return_value = 42

            deck = Deck(cards=[card], deck_name="Test_ok", id_format=1, id_user=10)
            deck_test_ok = service.insert_deck(deck)

            assert deck_test_ok is not None
            assert deck_test_ok.id_deck == 42
            deck_dao.insert_deck.assert_called_once()

        def test_insert_deck_wrong_type(self, service_test):
            service, *_ = service_test
            with pytest.raises(TypeError) as exc_info:
                service.insert_deck("not a deck")
            assert str(exc_info.value) == "Input must be a Deck instance."

        def test_insert_deck_invalid_format(self, service_test):
            service, _, format_dao, *_ = service_test

            format_dao.get_format_by_id.return_value = None
            deck = Deck(cards=[Card(id_card=1)], deck_name="Test", id_format=3, id_user=10)

            with pytest.raises(ValueError) as exc_info:
                service.insert_deck(deck)
            assert str(exc_info.value) == ("The format ID 3 specified for the deck does"
                                           " not exist.")

        def test_insert_deck_validation_fails(self, service_test):
            service, _, format_dao, *_ = service_test

            format_dao.get_format_by_id.return_value = Format(
                id_format=1,
                format_name="Standard",
                min_size=5,
                max_size=10,
                max_copies=4,
                banned_cards=[]
            )
            deck = Deck(cards=[Card(id_card=1)], deck_name="Test", id_format=1, id_user=10)

            with pytest.raises(ValueError) as exc_info:
                service.insert_deck(deck)
            assert str(exc_info.value) == ("Validation failed: Deck size 1 is outside the bounds"
                                           " [5, 10].")

        def test_insert_deck_dao_fails(self, service_test):
            service, deck_dao, format_dao, *_ = service_test

            format_dao.get_format_by_id.return_value = Format(
                id_format=1,
                format_name="Standard",
                min_size=1,
                max_size=10,
                max_copies=4,
                banned_cards=[]
            )
            deck_dao.insert_deck.return_value = None
            deck = Deck(cards=[Card(id_card=1)], deck_name="Test", id_format=1, id_user=10)
            result = service.insert_deck(deck)

            assert result is None

    class TestRandomizeDeck:
        def test_randomize_deck_ok(self, service_test):
            service, _, format_dao, card_dao, _ = service_test

            format_dao.get_format_by_id.return_value = Format(
                id_format=1,
                format_name="Standard",
                min_size=3,
                max_size=10,
                max_copies=4,
                banned_cards=[]
            )

            pool = [Card(id_card=i, card_name=f"Card{i}") for i in range(1, 11)]
            card_dao.get_random_card_sample.return_value = pool

            result = service.randomize_deck(
                id_format=1,
                source="global",
                pool=pool
            )

            assert len(result) >= 3
            assert len(result) <= 10
            assert all(hasattr(card, "source") and card.source == "global" for card in result)

        def test_randomize_deck_invalid_format(self, service_test):
            service, _, format_dao, *_ = service_test

            format_dao.get_format_by_id.return_value = None

            with pytest.raises(ValueError) as exc_info:
                service.randomize_deck(id_format=4, source="global")
            assert str(exc_info.value) == "The format ID 4 does not exist."

        def test_randomize_deck_with_favorites(self, service_test):
            service, _, format_dao, card_dao, favorite_dao = service_test

            format_dao.get_format_by_id.return_value = Format(
                id_format=1,
                format_name="Standard",
                min_size=3,
                max_size=10,
                max_copies=4,
                banned_cards=[]
            )

            fav_cards = [Card(id_card=i, card_name=f"Fav{i}") for i in range(1, 6)]
            favorite_dao.get_favorites_by_user.return_value = Favorite(cards=fav_cards)

            result = service.randomize_deck(
                id_format=1,
                source="favorites",
                id_user=10
            )

            assert len(result) >= 3
            assert len(result) <= 10
            assert favorite_dao.get_favorites_by_user.called
            assert all(hasattr(card, "source") and card.source == "favorites" for card in result)

        def test_randomize_deck_with_banned_cards(self, service_test):
            service, _, format_dao, *_ = service_test

            format_dao.get_format_by_id.return_value = Format(
                id_format=1,
                format_name="Standard",
                min_size=2,
                max_size=10,
                max_copies=4,
                banned_cards=[Card(id_card=5)]
            )

            pool = [Card(id_card=i, card_name=f"Card{i}") for i in range(1, 11)]
            result = service.randomize_deck(
                id_format=1,
                source="global",
                pool=pool
            )

            assert all(card.id_card != 5 for card in result)

        def test_randomize_deck_empty_pool(self, service_test):
            service, _, format_dao, *_ = service_test

            format_dao.get_format_by_id.return_value = Format(
                id_format=1,
                format_name="Standard",
                min_size=2,
                max_size=10,
                max_copies=4,
                banned_cards=[Card(id_card=i) for i in range(1, 11)]
            )

            pool = [Card(id_card=i, card_name=f"Card{i}") for i in range(1, 11)]

            with pytest.raises(ValueError) as exc_info:
                service.randomize_deck(id_format=1, source="global", pool=pool)
            assert "filtered pool contains no valid cards" in str(exc_info.value)

        def test_randomize_deck_invalid_pool_type(self, service_test):
            service, _, format_dao, *_ = service_test

            format_dao.get_format_by_id.return_value = Format(
                id_format=1,
                format_name="Standard",
                min_size=3,
                max_size=10,
                max_copies=4,
                banned_cards=[]
            )

            invalid_pool = ["card1", "card2"]

            with pytest.raises(TypeError) as exc_info:
                service.randomize_deck(id_format=1, source="global", pool=invalid_pool)
            assert "must be a list of Card objects" in str(exc_info.value)

        def test_randomize_deck_invalid_source(self, service_test):
            service, _, format_dao, *_ = service_test

            format_dao.get_format_by_id.return_value = Format(
                id_format=1,
                format_name="Standard",
                min_size=3,
                max_size=10,
                max_copies=4,
                banned_cards=[]
            )

            with pytest.raises(ValueError) as exc_info:
                service.randomize_deck(id_format=1, source="invalid_source")
            assert "source must be either 'favorites' or 'global'" in str(exc_info.value)

        def test_randomize_deck_favorites_too_small(self, service_test):
            service, _, format_dao, card_dao, favorite_dao = service_test

            format_dao.get_format_by_id.return_value = Format(
                id_format=1,
                format_name="Standard",
                min_size=10,
                max_size=20,
                max_copies=4,
                banned_cards=[]
            )

            fav_cards = [Card(id_card=i, card_name=f"Fav{i}") for i in range(1, 3)]
            favorite_dao.get_favorites_by_user.return_value = Favorite(cards=fav_cards)

            with pytest.raises(ValueError) as exc_info:
                service.randomize_deck(id_format=1, source="favorites", id_user=42)
            assert "Favorites pool too small to reach minimum format size" in str(exc_info.value)


    class TestAddCard:
        def test_add_card_ok(self, service_test):
            service, deck_dao, format_dao, card_dao, _ = service_test

            card1 = Card(id_card=1, card_name="Card1")
            card2 = Card(id_card=2, card_name="Card2")
            format_dao.get_format_by_id.return_value = Format(
                id_format=1,
                format_name="Standard",
                min_size=1,
                max_size=10,
                max_copies=4,
                banned_cards=[]
            )
            card_dao.get_by_parameter.return_value = [card2]
            deck_dao.add_card_to_deck.return_value = None
            deck = Deck(id_deck=1, cards=[card1], deck_name="Deck_test", id_format=1, id_user=10)
            result = service.add_card(deck, id_card=2, qty=2)

            assert result is True
            assert len(deck.cards) == 3
            deck_dao.add_card_to_deck.assert_called_once_with(1, card2.id_card, 2)

        def test_add_card_exceeds_max_size(self, service_test):
            service, _, format_dao, card_dao, _ = service_test

            format_dao.get_format_by_id.return_value = Format(
                id_format=1,
                format_name="Standard",
                min_size=1,
                max_size=5,
                max_copies=4,
                banned_cards=[]
            )
            card_dao.get_by_parameter.return_value = [Card(id_card=2)]
            deck = Deck(
                id_deck=1,
                cards=[Card(id_card=1)] * 5,
                deck_name="Test",
                id_format=1,
                id_user=10
            )
            with pytest.raises(ValueError) as exc_info:
                service.add_card(deck, id_card=2, qty=1)
            assert str(exc_info.value) == ("Adding 1 cards exceeds maximum deck size 5.")

        def test_add_card_exceeds_max_copies(self, service_test):
            service, _, format_dao, card_dao, _ = service_test

            format_dao.get_format_by_id.return_value = Format(
                id_format=1,
                format_name="Standard",
                min_size=1,
                max_size=10,
                max_copies=2,
                banned_cards=[]
            )
            card1 = Card(id_card=1)
            card_dao.get_by_parameter.return_value = [card1]
            deck = Deck(
                id_deck=1,
                cards=[card1, card1],
                deck_name="Test",
                id_format=1,
                id_user=10
            )

            with pytest.raises(ValueError) as exc_info:
                service.add_card(deck, id_card=1, qty=1)
            assert "exceed maximum copies limit" in str(exc_info.value)

        def test_add_card_banned(self, service_test):
            service, _, format_dao, card_dao, _ = service_test

            format_dao.get_format_by_id.return_value = Format(
                id_format=1,
                format_name="Standard",
                min_size=1,
                max_size=10,
                max_copies=4,
                banned_cards=[Card(id_card=2)]
            )
            card_dao.get_by_parameter.return_value = [Card(id_card=2)]
            deck = Deck(id_deck=1, cards=[], deck_name="Test", id_format=1, id_user=10)

            with pytest.raises(ValueError) as exc_info:
                service.add_card(deck, id_card=2, qty=1)
            assert "is banned" in str(exc_info.value)

        def test_add_card_not_found(self, service_test):
            service, _, format_dao, card_dao, _ = service_test

            format_dao.get_format_by_id.return_value = Format(
                id_format=1,
                format_name="Standard",
                min_size=1,
                max_size=10,
                max_copies=4,
                banned_cards=[]
            )
            card_dao.get_by_parameter.return_value = []
            deck = Deck(id_deck=1, cards=[], deck_name="Test", id_format=1, id_user=10)

            with pytest.raises(ValueError) as exc_info:
                service.add_card(deck, id_card=4, qty=1)
            assert "Card ID 4 not found" in str(exc_info.value)

    class TestRemoveCard:
        def test_remove_card_ok(self, service_test):
            service, deck_dao, *_ = service_test

            card1 = Card(id_card=1)
            deck = Deck(
                id_deck=1,
                cards=[card1, card1, card1],
                deck_name="Test",
                id_format=1,
                id_user=10
            )
            deck_dao.remove_card_from_deck.return_value = None
            result = service.remove_card(deck, id_card=1, qty=2)

            assert result is True
            assert len(deck.cards) == 1
            deck_dao.remove_card_from_deck.assert_called_once_with(1, 1, 2)

        def test_remove_card_wrong_type(self, service_test):
            service, *_ = service_test

            with pytest.raises(TypeError) as exc_info:
                service.remove_card("not a deck", id_card=1, qty=1)
            assert "deck must be a Deck" in str(exc_info.value)

        def test_remove_card_exceeds_quantity(self, service_test):
            service, *_ = service_test

            card1 = Card(id_card=1)
            deck = Deck(
                id_deck=1,
                cards=[card1],
                deck_name="Test",
                id_format=1,
                id_user=10
            )
            with pytest.raises(ValueError) as exc_info:
                service.remove_card(deck, id_card=1, qty=5)
            assert "Cannot remove 5 copies" in str(exc_info.value)

        def test_remove_card_dao_fails_rollback(self, service_test):
            service, deck_dao, _, card_dao, _ = service_test

            card1 = Card(id_card=1)
            deck = Deck(
                id_deck=1,
                cards=[card1, card1],
                deck_name="Test",
                id_format=1,
                id_user=10
            )
            deck_dao.remove_card_from_deck.side_effect = Exception("DB Error")
            card_dao.get_by_parameter.return_value = [card1]
            result = service.remove_card(deck, id_card=1, qty=1)

            assert result is False
            assert len(deck.cards) == 2  # Rollback

    class TestGetDeck:
        def test_get_deck_ok(self, service_test):
            service, deck_dao, *_ = service_test

            expected_deck = Deck(
                id_deck=1,
                cards=[Card(id_card=1)],
                deck_name="Deck_test",
                id_format=1,
                id_user=10
            )
            deck_dao.get_deck_by_id.return_value = expected_deck
            result = service.get_deck(id_deck=1)

            assert result == expected_deck
            deck_dao.get_deck_by_id.assert_called_once_with(1)

        def test_get_deck_not_found(self, service_test):
            service, deck_dao, *_ = service_test

            deck_dao.get_deck_by_id.return_value = None
            result = service.get_deck(id_deck=7)

            assert result is None

        def test_get_deck_dao_error(self, service_test):
            service, deck_dao, *_ = service_test

            deck_dao.get_deck_by_id.side_effect = Exception("DB Error")
            result = service.get_deck(id_deck=1)

            assert result is None

    class TestDeleteDeck:
        def test_delete_deck_ok(self, service_test):
            """
            Deck exists, belongs to the user, DAO deletion succeeds -> returns True.
            """
            service, deck_dao, *_ = service_test

            deck = Deck(
                id_deck=1,
                cards=[],
                deck_name="My Deck",
                id_format=1,
                id_user=10
            )
            deck_dao.get_deck_by_id.return_value = deck

            result = service.delete_deck(id_deck=1, id_user=10)

            assert result is True
            deck_dao.get_deck_by_id.assert_called_once_with(1)
            deck_dao.delete_deck.assert_called_once_with(1)

        def test_delete_deck_not_found(self, service_test):
            """
            Deck does not exist -> ValueError is raised.
            """
            service, deck_dao, *_ = service_test

            deck_dao.get_deck_by_id.return_value = None

            with pytest.raises(ValueError) as exc_info:
                service.delete_deck(id_deck=99, id_user=10)

            assert str(exc_info.value) == "Deck ID 99 not found."
            deck_dao.get_deck_by_id.assert_called_once_with(99)
            deck_dao.delete_deck.assert_not_called()

        def test_delete_deck_forbidden_user(self, service_test):
            """
            Deck exists but belongs to another user -> PermissionError is raised.
            """
            service, deck_dao, *_ = service_test

            deck = Deck(
                id_deck=2,
                cards=[],
                deck_name="Other User Deck",
                id_format=1,
                id_user=999
            )
            deck_dao.get_deck_by_id.return_value = deck

            with pytest.raises(PermissionError) as exc_info:
                service.delete_deck(id_deck=2, id_user=10)

            assert (
                str(exc_info.value)
                == "User 10 is not allowed to delete deck 2."
            )
            deck_dao.get_deck_by_id.assert_called_once_with(2)
            deck_dao.delete_deck.assert_not_called()

        def test_delete_deck_dao_error(self, service_test):
            """
            Unexpected DAO error during deletion -> service returns False.
            """
            service, deck_dao, *_ = service_test

            deck = Deck(
                id_deck=3,
                cards=[],
                deck_name="Buggy Deck",
                id_format=1,
                id_user=10
            )
            deck_dao.get_deck_by_id.return_value = deck
            deck_dao.delete_deck.side_effect = Exception("DB Error")

            result = service.delete_deck(id_deck=3, id_user=10)

            assert result is False
            deck_dao.get_deck_by_id.assert_called_once_with(3)
            deck_dao.delete_deck.assert_called_once_with(3)

    class TestListItems:
        def test_list_items_ok(self, service_test):
            service, deck_dao, *_ = service_test
            decks = [
                Deck(id_deck=1, cards=[], deck_name="Deck1", id_format=1, id_user=10),
                Deck(id_deck=2, cards=[], deck_name="Deck2", id_format=1, id_user=10),
            ]
            deck_dao.get_deck_by_user.return_value = decks
            result = service.list_items(id_user=10)

            assert len(result) == 2
            assert result == decks
            deck_dao.get_deck_by_user.assert_called_once_with(10)

        def test_list_items_empty(self, service_test):
            service, deck_dao, *_ = service_test

            deck_dao.get_deck_by_user.return_value = None
            result = service.list_items(id_user=10)

            assert result == []

        def test_list_items_dao_error(self, service_test):
            service, deck_dao, *_ = service_test

            deck_dao.get_deck_by_user.side_effect = Exception("DB Error")
            result = service.list_items(id_user=10)

            assert result == []
