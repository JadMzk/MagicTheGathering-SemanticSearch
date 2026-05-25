"""Test implementation for the class DeckDAO."""
from src.business_object.deck import Deck


class TestDeckDAO:
    def test_insert_deck_success(self, deck_dao, sample_deck, clean_database):
        """Tests the insertion of a complete deck"""
        # given & when:
        id_deck = deck_dao.insert_deck(sample_deck)
        # assert:
        assert id_deck is not None
        assert isinstance(id_deck, int)
        assert id_deck > 0

    def test_insert_deck_with_multiple_cards(self, deck_dao, sample_deck_with_multiple_cards,
                                             clean_database):
        """Tests the insertion of a deck with multiple cards"""
        # given:
        id_deck = deck_dao.insert_deck(sample_deck_with_multiple_cards)
        # when:
        retrieved_deck = deck_dao.get_deck_by_id(id_deck)
        # assert:
        assert retrieved_deck is not None
        assert len(retrieved_deck.cards) == len(sample_deck_with_multiple_cards.cards)

    def test_get_deck_by_id_existing(self, deck_dao, sample_deck_in_db, clean_database):
        """Tests the recuperation of an existing deck by its ID"""
        # given & when:
        deck = deck_dao.get_deck_by_id(sample_deck_in_db.id_deck)
        # assert:
        assert deck is not None
        assert deck.id_deck == sample_deck_in_db.id_deck
        assert deck.deck_name == sample_deck_in_db.deck_name
        assert deck.id_user == sample_deck_in_db.id_user
        assert deck.id_format == sample_deck_in_db.id_format

    def test_get_deck_by_id_nonexistent(self, deck_dao, clean_database):
        """Tests the recuperation of an non-existing deck"""
        # when:
        deck = deck_dao.get_deck_by_id(99999)
        # assert:
        assert deck is None

    def test_get_deck_by_user_with_decks(self, deck_dao, multiple_decks_same_user_in_db,
                                         clean_database):
        """Tests the recuperation of all decks from a user"""
        # given & when:
        id_user = multiple_decks_same_user_in_db[0].id_user
        decks = deck_dao.get_deck_by_user(id_user)
        # assert:
        assert decks is not None
        assert len(decks) == len(multiple_decks_same_user_in_db)
        assert all(deck.id_user == id_user for deck in decks)

    def test_get_deck_by_user_no_decks(self, deck_dao, clean_database):
        """Tests the recuperation of all decks from a deckless user"""
        decks = deck_dao.get_deck_by_user(99999)
        assert decks == []

    def test_add_card_to_deck_new_card(self, deck_dao, sample_deck_in_db, sample_card3_in_db,
                                       clean_database):
        """Tests the addition of a new card to a the deck"""
        # given:
        initial_deck = deck_dao.get_deck_by_id(sample_deck_in_db.id_deck)
        initial_card_count = len(initial_deck.cards)
        # when:
        deck_dao.add_card_to_deck(sample_deck_in_db.id_deck, sample_card3_in_db.id_card, quantity=2)
        updated_deck = deck_dao.get_deck_by_id(sample_deck_in_db.id_deck)
        assert len(updated_deck.cards) == initial_card_count + 2

    def test_add_card_to_deck_existing_card(self, deck_dao, sample_deck_in_db, clean_database):
        """Test : adding a card already in the deck"""
        # given:
        initial_deck = deck_dao.get_deck_by_id(sample_deck_in_db.id_deck)
        first_card_id = initial_deck.cards[0].id_card
        initial_count = sum(1 for card in initial_deck.cards if card.id_card == first_card_id)
        # when:
        deck_dao.add_card_to_deck(sample_deck_in_db.id_deck, first_card_id, quantity=3)
        updated_deck = deck_dao.get_deck_by_id(sample_deck_in_db.id_deck)
        updated_count = sum(1 for card in updated_deck.cards if card.id_card == first_card_id)
        # assert:
        assert updated_count == initial_count + 3

    def test_remove_card_from_deck_partial(self, deck_dao, sample_deck_with_duplicates_in_db,
                                           clean_database):
        """Test : deletion of partial exemplaties of a deck card"""
        # given:
        initial_deck = deck_dao.get_deck_by_id(sample_deck_with_duplicates_in_db.id_deck)
        first_card_id = initial_deck.cards[0].id_card
        initial_count = sum(1 for card in initial_deck.cards if card.id_card == first_card_id)
        # when:
        deck_dao.remove_card_from_deck(sample_deck_with_duplicates_in_db.id_deck,
                                       first_card_id, quantity=1)
        updated_deck = deck_dao.get_deck_by_id(sample_deck_with_duplicates_in_db.id_deck)
        updated_count = sum(1 for card in updated_deck.cards if card.id_card == first_card_id)
        # assert:
        assert updated_count == initial_count - 1

    def test_remove_card_from_deck_complete(self, deck_dao, sample_deck_in_db, clean_database):
        """Test : deletion of all examplaries of a deck card"""
        # given:
        initial_deck = deck_dao.get_deck_by_id(sample_deck_in_db.id_deck)
        first_card_id = initial_deck.cards[0].id_card
        card_count = sum(1 for card in initial_deck.cards if card.id_card == first_card_id)
        # when:
        deck_dao.remove_card_from_deck(sample_deck_in_db.id_deck,
                                       first_card_id, quantity=card_count)
        updated_deck = deck_dao.get_deck_by_id(sample_deck_in_db.id_deck)
        remaining_count = sum(1 for card in updated_deck.cards if card.id_card == first_card_id)
        # assert:
        assert remaining_count == 0

    def test_delete_deck(self, deck_dao, sample_deck_in_db, clean_database):
        """Test : deck deletion"""
        # given:
        id_deck = sample_deck_in_db.id_deck
        # when:
        deck_dao.delete_deck(id_deck)
        deleted_deck = deck_dao.get_deck_by_id(id_deck)
        # assertS
        assert deleted_deck is None

    def test_update_deck_format(self, deck_dao, sample_deck_in_db, sample_format_in_db,
                                clean_database):
        """Tests the update of a deck's format"""
        # given:
        updated_deck = Deck(
            id_deck=sample_deck_in_db.id_deck,
            id_user=sample_deck_in_db.id_user,
            deck_name=sample_deck_in_db.deck_name,
            id_format=sample_format_in_db.id_format,
            cards=sample_deck_in_db.cards
        )
        # when:
        deck_dao.update_deck(updated_deck)
        retrieved_deck = deck_dao.get_deck_by_id(sample_deck_in_db.id_deck)
        # assert:
        assert retrieved_deck.id_format == sample_format_in_db.id_format

    def test_update_deck_cards(self, deck_dao, sample_deck_in_db, sample_card3_in_db,
                               clean_database):
        """Tests the complete update of a deck's cards"""
        # given:
        new_cards = [sample_card3_in_db] * 4
        updated_deck = Deck(
            id_deck=sample_deck_in_db.id_deck,
            id_user=sample_deck_in_db.id_user,
            deck_name=sample_deck_in_db.deck_name,
            id_format=sample_deck_in_db.id_format,
            cards=new_cards
        )
        # when:
        deck_dao.update_deck(updated_deck)
        retrieved_deck = deck_dao.get_deck_by_id(sample_deck_in_db.id_deck)
        # assert:
        assert len(retrieved_deck.cards) == 4
        assert all(card.id_card == sample_card3_in_db.id_card for card in retrieved_deck.cards)

    def test_count_deck_by_users_with_decks(self, deck_dao, multiple_decks_same_user_in_db,
                                            clean_database):
        """Test : counting decks of a user with multiple decks"""
        # given:
        id_user = multiple_decks_same_user_in_db[0].id_user
        # when:
        count = deck_dao.count_deck_by_users(id_user)
        # assert:
        assert count == len(multiple_decks_same_user_in_db)

    def test_count_deck_by_users_no_decks(self, deck_dao, clean_database):
        """Tests counting decks for a deckless user"""
        count = deck_dao.count_deck_by_users(99999)
        assert count == 0

    def test_insert_deck_empty_cards(self, deck_dao, sample_deck_empty, clean_database):
        """Tests the insertion of a deck without cards"""
        # given:
        id_deck = deck_dao.insert_deck(sample_deck_empty)
        assert id_deck is not None
        # when:
        retrieved_deck = deck_dao.get_deck_by_id(id_deck)
        # assert:
        assert len(retrieved_deck.cards) == 0

    def test_get_deck_preserves_card_quantities(self, deck_dao, sample_deck_with_duplicates_in_db,
                                                clean_database):
        """Tests the preservation of quantities when retrieving a deck"""
        # given:
        original_card_counts = {}
        for card in sample_deck_with_duplicates_in_db.cards:
            original_card_counts[card.id_card] = original_card_counts.get(card.id_card, 0) + 1
        # when:
        retrieved_deck = deck_dao.get_deck_by_id(sample_deck_with_duplicates_in_db.id_deck)
        retrieved_card_counts = {}
        for card in retrieved_deck.cards:
            retrieved_card_counts[card.id_card] = retrieved_card_counts.get(card.id_card, 0) + 1
        # assert:
        assert original_card_counts == retrieved_card_counts

    def test_multiple_users_different_decks(self, deck_dao, multiple_users_with_decks_in_db,
                                            clean_database):
        """Tests that each user retrieves only its own decks"""
        for user_id, expected_decks in multiple_users_with_decks_in_db.items():
            # when:
            user_decks = deck_dao.get_deck_by_user(user_id)
            # assert:
            assert len(user_decks) == len(expected_decks)
            assert all(deck.id_user == user_id for deck in user_decks)

    def test_delete_deck_cascades_to_deck_cards(self, deck_dao, sample_deck_in_db,
                                                db_connector_test, clean_database):
        """Tests that deleting a deck also deletes the corresponding cards in deck_cards"""
        id_deck = sample_deck_in_db.id_deck
        deck_dao.delete_deck(id_deck)
        with db_connector_test.connection as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT COUNT(*) FROM deck_cards WHERE id_deck = %(id_deck)s",
                    {"id_deck": id_deck}
                )
                count = cursor.fetchone()["count"]
                assert count == 0
