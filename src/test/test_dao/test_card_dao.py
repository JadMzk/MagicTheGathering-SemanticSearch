"""Test implementation for the class CardDAO."""
import pytest
import logging
from src.business_object.card import Card


class TestCardDAOGetByParameter:
    """
    Test suite for the get_by_parameter method.
    """

    def test_get_by_card_name_found(self, card_dao, sample_card_4, clean_database):
        """
        Test retrieving a card by its exact name.
        """
        # given:
        id_card = card_dao.insert_card(sample_card_4)
        assert id_card is not None
        # act:
        cards = card_dao.get_by_parameter("card_name", "Test Lightning Bolt", nb_cards=1)
        # assert:
        assert len(cards) > 0
        assert cards[0].card_name.strip('"') == "Test Lightning Bolt"
        assert isinstance(cards[0], Card)

    def test_get_by_card_name_not_found(self, card_dao, clean_database):
        """
        Test retrieving a card by a name that doesn't exist.
        """
        cards = card_dao.get_by_parameter(
            "card_name",
            "NonExistentCardName12345",
            nb_cards=5
        )
        assert len(cards) == 0

    def test_get_by_mana_value(self, card_dao, sample_card_4, clean_database):
        """
        Test retrieving cards by mana value.
        """
        # given:
        id_card = card_dao.insert_card(sample_card_4)
        assert id_card is not None
        # act:
        cards = card_dao.get_by_parameter("mana_value", 1, nb_cards=1)
        # assert:
        assert len(cards) > 0
        for card in cards:
            assert card.mana_value == 1

    def test_get_by_types_single(self, card_dao, sample_creature_card, clean_database):
        """
        Test retrieving cards by a single type.
        """
        # given:
        id_card = card_dao.insert_card(sample_creature_card)
        assert id_card is not None
        # act:
        cards = card_dao.get_by_parameter("types", "Creature", nb_cards=1)
        # assert:
        assert len(cards) > 0
        assert "Creature" in cards[0].types

    def test_get_by_types_multiple(self, card_dao, sample_card_4, sample_creature_card,
                                   clean_database):
        """
        Test retrieving cards by multiple types (OR condition).
        """
        # given:
        id_card1 = card_dao.insert_card(sample_card_4)
        id_card2 = card_dao.insert_card(sample_creature_card)
        assert id_card1 is not None and id_card2 is not None
        # act:
        cards = card_dao.get_by_parameter(
            "types",
            ["Creature", "Instant"],
            nb_cards=2
        )
        # assert:
        assert len(cards) > 0
        for card in cards:
            assert any(t in card.types for t in ["Creature", "Instant"])

    def test_get_by_subtypes(self, card_dao, sample_card_girl, sample_card, clean_database):
        """
        Test retrieving cards by subtype.
        """
        # given :
        card_dao.insert_card(sample_card)
        card_dao.insert_card(sample_card_girl)
        # act:
        cards = card_dao.get_by_parameter("subtypes", ["Elf", "Warrior"], nb_cards=2)
        # assert:
        assert len(cards) > 0
        for card in cards:
            assert any(st in card.subtypes for st in ["Elf", "Warrior"])
            # assert all(st in card.subtypes for st in ["Elf", "Warrior"])

    def test_get_by_supertypes(self, card_dao, sample_card, sample_card_girl, clean_database):
        """
        Test retrieving cards by supertype.
        """
        # given :
        card_dao.insert_card(sample_card)
        card_dao.insert_card(sample_card_girl)
        # act:
        cards = card_dao.get_by_parameter("supertypes", "Legendary", nb_cards=2)
        assert len(cards) > 0
        for card in cards:
            assert "Legendary" in card.supertypes

    def test_get_by_parameter_limit(self, card_dao, clean_database):
        """
        Test that the nb_cards limit is respected.
        """
        limit = 3
        cards = card_dao.get_by_parameter("types", "Creature", nb_cards=limit)
        assert len(cards) <= limit

    def test_get_by_invalid_parameter(self, card_dao, clean_database):
        """
        Test that an invalid parameter raises ValueError.
        """
        with pytest.raises(ValueError, match="Unsupported parameter"):
            card_dao.get_by_parameter("invalid_param", "value", nb_cards=5)


class TestCardDAOInsertCard:
    """
    Test suite for the insert_card method.
    """

    def test_insert_card_success(self, card_dao, sample_card_4, clean_database):
        """
        Test successful insertion of a card.
        """
        # Insert the card
        id_card = card_dao.insert_card(sample_card_4)
        assert id_card is not None
        assert isinstance(id_card, int)
        assert id_card > 0
        assert sample_card_4.id_card == id_card

    def test_insert_card_with_types_and_subtypes(self, card_dao, sample_creature_card,
                                                 clean_database):
        """
        Test inserting a card with types and subtypes.
        """
        id_card = card_dao.insert_card(sample_creature_card)
        assert id_card is not None
        # Verify the card was inserted correctly
        retrieved_cards = card_dao.get_by_parameter(
            parameter="id_card_magic",
            value=sample_creature_card.id_card_magic,
            nb_cards=1
        )
        assert len(retrieved_cards) == 1
        retrieved_card = retrieved_cards[0]
        assert "Creature" in retrieved_card.types
        assert "Bear" in retrieved_card.subtypes
        assert retrieved_card.power == "2"
        assert retrieved_card.toughness == "2"

    def test_insert_card_duplicate_id_magic(self, card_dao, sample_card_4, clean_database):
        """
        Test that inserting a card with duplicate id_card_magic fails.
        """
        # Insert first time
        id_card = card_dao.insert_card(sample_card_4)
        assert id_card is not None
        # Try to insert again with same id_card_magic
        duplicate_card = Card(
            id_card=None,
            id_card_magic=sample_card_4.id_card_magic,
            card_name="Different Name",
            mana_cost="{U}",
            mana_value=1,
            types=["Instant"],
            supertypes=[],
            subtypes=[],
            text="Different text",
            power="",
            toughness=""
        )
        with pytest.raises(Exception):  # Should raise integrity error
            card_dao.insert_card(duplicate_card)


class TestCardDAODeleteCard:
    """
    Test suite for the delete_card method.
    """

    def test_delete_card_success(self, card_dao, sample_card_4, clean_database):
        """
        Test successful deletion of a card.
        """
        # First insert a card
        id_card = card_dao.insert_card(sample_card_4)
        assert id_card is not None
        # Delete the card
        result = card_dao.delete_card(id_card)
        assert result is True
        # Verify deletion
        cards = card_dao.get_by_parameter(
            "id_card_magic",
            sample_card_4.id_card_magic,
            nb_cards=1
        )
        assert len(cards) == 0

    def test_delete_card_not_found(self, card_dao, clean_database):
        """
        Test deleting a card that doesn't exist.
        """
        result = card_dao.delete_card(999999)
        assert result is False

    def test_delete_card_cascades(self, card_dao, sample_creature_card, clean_database):
        """
        Test that deleting a card also deletes associated type/subtype entries.
        """
        # Insert a card with types and subtypes
        id_card = card_dao.insert_card(sample_creature_card)
        # Delete the card
        result = card_dao.delete_card(id_card)
        assert result is True
        # Verify the card and its relationships are gone
        cards = card_dao.get_by_parameter(
            "id_card_magic",
            sample_creature_card.id_card_magic,
            nb_cards=1
        )
        assert len(cards) == 0


class TestCardDAOGetMaxId:
    """
    Tests for the get_max_id method.
    """

    def test_get_max_id(self, card_dao, sample_card_4, clean_database):
        """
        Test retrieving the maximum card ID.
        """
        # given :
        card_dao.insert_card(sample_card_4)
        # act:
        max_id = card_dao.get_max_id()
        # assert :
        assert max_id is not None
        assert isinstance(max_id, int)
        assert max_id > 0


class TestCardDAOGetRandomCardSample:
    """
    Tests for the get_random_card_sample method.
    """

    def test_get_random_card_sample_default_size(self, card_dao):
        """
        Test retrieving a random sample with default size.
        """
        cards = card_dao.get_random_card_sample()
        assert isinstance(cards, list)
        assert len(cards) <= 500
        assert all(isinstance(card, Card) for card in cards)

    def test_get_random_card_sample_custom_size(self, card_dao):
        """
        Test retrieving a random sample with custom size.
        """
        sample_size = 10
        cards = card_dao.get_random_card_sample(sample_size=sample_size)
        assert len(cards) <= sample_size
        assert all(isinstance(card, Card) for card in cards)

    def test_get_random_card_sample_invalid_size(self, card_dao):
        """
        Test that invalid sample size defaults to 500.
        """
        cards = card_dao.get_random_card_sample(sample_size=-5)
        # Should default to 500
        assert isinstance(cards, list)
        assert len(cards) <= 500

    def test_get_random_card_sample_randomness(self, card_dao):
        """
        Test that multiple calls return different samples (probabilistically).
        """
        sample1 = card_dao.get_random_card_sample(sample_size=20)
        sample2 = card_dao.get_random_card_sample(sample_size=20)
        # Extract card IDs
        ids1 = {card.id_card for card in sample1}
        ids2 = {card.id_card for card in sample2}
        # With random sampling, they should likely differ
        # (this could fail with very small databases)
        assert ids1 != ids2 or len(sample1) < 20


class TestCardDAOFindByEmbedding:
    """
    Test suite for the find_by_embedding method.
    """

    def test_find_by_embedding_success(self, card_dao):
        """
        Test finding cards by embedding vector.
        """
        # Create a sample embedding vector (dimension should match your embeddings)
        sample_vector = [0.1] * 384  # Adjust dimension as needed
        cards = card_dao.find_by_embedding(
            vector=sample_vector,
            nb_neighbours=5,
            embedding_type="general"
        )
        assert isinstance(cards, list)
        assert len(cards) <= 5
        assert all(isinstance(card, Card) for card in cards)

    def test_find_by_embedding_different_types(self, card_dao):
        """
        Test finding cards with different embedding types.
        """
        sample_vector = [0.1] * 384
        cards_general = card_dao.find_by_embedding(
            vector=sample_vector,
            nb_neighbours=3,
            embedding_type="general"
        )
        cards_specific = card_dao.find_by_embedding(
            vector=sample_vector,
            nb_neighbours=3,
            embedding_type="specific"
        )
        # Both should return valid results
        assert isinstance(cards_general, list)
        assert isinstance(cards_specific, list)

    def test_find_by_embedding_empty_result(self, card_dao):
        """
        Test finding cards when no embeddings exist for the type.
        """
        sample_vector = [0.1] * 384
        cards = card_dao.find_by_embedding(
            vector=sample_vector,
            nb_neighbours=5,
            embedding_type="nonexistent_type"
        )
        assert isinstance(cards, list)
        assert len(cards) == 0


class TestCardDAOGetUrl:
    """
    Tests for the get_url method.
    """

    def test_get_url_found(self, card_dao, clean_database, sample_creature_card):
        """
        Test retrieving a URL for an existing card.
        """
        # given:
        card_dao.insert_card(sample_creature_card)
        # act:
        cards = card_dao.get_by_parameter("types", "Creature", nb_cards=1)
        # assert:
        assert len(cards) == 1
        card = cards[0]
        url = card_dao.get_url(card.id_card_magic)
        if url:  # Some cards might not have images
            assert isinstance(url, str)
            assert url.startswith("http")

    def test_get_url_not_found(self, card_dao, clean_database):
        """
        Test retrieving a URL for a non-existent card.
        """
        url = card_dao.get_url("nonexistent-magic-id-12345")
        assert url is None


class TestCardDAOGetCardsByIds:
    """
    Test suite for the get_cards_by_ids method.
    """

    def test_get_cards_by_ids_success(self, card_dao, sample_card_4, sample_creature_card):
        """
        Test retrieving multiple cards by their IDs.
        """
        # Insert test cards
        id1 = card_dao.insert_card(sample_card_4)
        id2 = card_dao.insert_card(sample_creature_card)

        # Retrieve by IDs
        cards_map = card_dao.get_cards_by_ids([id1, id2])
        assert len(cards_map) == 2
        assert id1 in cards_map
        assert id2 in cards_map
        assert isinstance(cards_map[id1], Card)
        assert isinstance(cards_map[id2], Card)

        # Cleanup
        card_dao.delete_card(id1)
        card_dao.delete_card(id2)

    def test_get_cards_by_ids_empty_list(self, card_dao):
        """
        Test retrieving cards with an empty ID list.
        """
        cards_map = card_dao.get_cards_by_ids([])
        assert cards_map == {}

    def test_get_cards_by_ids_not_found(self, card_dao):
        """
        Test retrieving cards with non-existent IDs.
        """
        cards_map = card_dao.get_cards_by_ids([999999, 999998])
        assert cards_map == {}

    def test_get_cards_by_ids_partial_match(self, card_dao, sample_card_4, clean_database):
        """
        Test retrieving cards where only some IDs exist.
        """
        # Insert one card
        id_card = card_dao.insert_card(sample_card_4)
        # Query with one valid and one invalid ID
        cards_map = card_dao.get_cards_by_ids([id_card, 999999])
        assert len(cards_map) == 1
        assert id_card in cards_map
        assert 999999 not in cards_map
        # Cleanup
        card_dao.delete_card(id_card)


class TestCardDAOHelperMethods:
    """
    Test suite for internal helper methods.
    """

    def test_build_card_from_row(self, card_dao):
        """
        Test that _build_card_from_row constructs a complete Card object.
        """
        # Get a card through normal means
        cards = card_dao.get_by_parameter("types", "Creature", nb_cards=1)
        if len(cards) > 0:
            card = cards[0]
            # Verify all attributes are populated
            assert card.id_card is not None
            assert card.id_card_magic is not None
            assert card.card_name is not None
            assert isinstance(card.types, list)
            assert isinstance(card.supertypes, list)
            assert isinstance(card.subtypes, list)


class TestCardDAOEdgeCases:
    """
    Test suite for edge cases and error handling.
    """

    def test_null_values_handling(self, card_dao):
        """
        Test that NULL values in the database are handled properly.
        """
        # Create a minimal card with many NULL fields
        minimal_card = Card(
            id_card=None,
            id_card_magic="test-minimal-001",
            card_name="Minimal Card",
            mana_cost="",
            mana_value=0,
            types=[],
            supertypes=[],
            subtypes=[],
            text="",
            power="",
            toughness=""
        )
        id_card = card_dao.insert_card(minimal_card)
        assert id_card is not None
        # Retrieve and verify
        retrieved = card_dao.get_by_parameter(
            "id_card_magic",
            "test-minimal-001",
            nb_cards=1
        )
        assert len(retrieved) == 1
        card = retrieved[0]
        assert card.card_name == "Minimal Card"
        assert card.mana_cost == ""
        assert card.text == ""
        # Cleanup
        card_dao.delete_card(id_card)

    def test_special_characters_in_card_name(self, card_dao):
        """
        Test handling of special characters in card names.
        """
        special_card = Card(
            id_card=None,
            id_card_magic="test-special-001",
            card_name='Test "Card" with \'Quotes\'',
            mana_cost="{1}",
            mana_value=1,
            types=["Artifact"],
            supertypes=[],
            subtypes=[],
            text="",
            power="",
            toughness=""
        )
        id_card = card_dao.insert_card(special_card)
        assert id_card is not None
        # Cleanup
        card_dao.delete_card(id_card)

    def test_large_text_field(self, card_dao):
        """
        Test handling of very long text fields.
        """
        long_text = "This is a very long card text. " * 100
        long_text_card = Card(
            id_card=None,
            id_card_magic="test-long-text-001",
            card_name="Long Text Card",
            mana_cost="{5}",
            mana_value=5,
            types=["Enchantment"],
            supertypes=[],
            subtypes=[],
            text=long_text,
            power="",
            toughness=""
        )
        id_card = card_dao.insert_card(long_text_card)
        assert id_card is not None
        # Cleanup
        card_dao.delete_card(id_card)


# Pytest configuration and hooks

@pytest.fixture(scope="session", autouse=True)
def setup_test_logging():
    """
    Configure logging for tests.
    """
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )


def pytest_configure(config):
    """
    Add custom markers.
    """
    config.addinivalue_line(
        "markers", "integration: mark test as an integration test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
