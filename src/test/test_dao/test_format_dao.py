"""Test implementation for the class FormatDAO."""
import pytest
from src.business_object.format import Format


class TestFormatDAO:

    def test_insert_format_minimal(self, format_dao, clean_database, sample_format_minimal):
        """Test l'insertion d'un format sans cartes bannies"""
        # Act
        id_format = format_dao.insert_format(sample_format_minimal)

        # Assert
        assert id_format is not None
        assert isinstance(id_format, int)
        assert id_format > 0

        # Vérifier que le format a bien été inséré
        inserted_format = format_dao.get_format_by_id(id_format)
        assert inserted_format is not None
        assert inserted_format.format_name == "Standard"
        assert inserted_format.min_size == 60
        assert inserted_format.max_size == 100
        assert inserted_format.max_copies == 4
        assert len(inserted_format.banned_cards) == 0

    def test_insert_format_with_banned_cards(self, format_dao, clean_database,
                                             sample_card_in_db, sample_card2_in_db):
        """Test l'insertion d'un format avec des cartes bannies"""
        # Arrange
        format_with_banned = Format(
            id_format=None,
            format_name="Modern",
            min_size=60,
            max_size=100,
            max_copies=4,
            banned_cards=[sample_card_in_db, sample_card2_in_db]
        )

        # Act
        id_format = format_dao.insert_format(format_with_banned)

        # Assert
        assert id_format is not None
        inserted_format = format_dao.get_format_by_id(id_format)
        assert inserted_format is not None
        assert len(inserted_format.banned_cards) == 2

        banned_ids = [card.id_card for card in inserted_format.banned_cards]
        assert sample_card_in_db.id_card in banned_ids
        assert sample_card2_in_db.id_card in banned_ids

    def test_insert_format_unique_name(self, format_dao, clean_database, sample_format_minimal):
        """Test que deux formats ne peuvent pas avoir le même nom"""
        # Arrange
        format_dao.insert_format(sample_format_minimal)

        duplicate_format = Format(
            id_format=None,
            format_name="Standard",  # Même nom
            min_size=40,
            max_size=80,
            max_copies=3,
            banned_cards=[]
        )

        # Act & Assert - Doit lever une exception (violation de contrainte unique)
        with pytest.raises(Exception):
            format_dao.insert_format(duplicate_format)

    def test_insert_format_returns_valid_id(self, format_dao, clean_database):
        """Test que l'insertion retourne un ID valide"""
        # Arrange
        new_format = Format(
            id_format=None,
            format_name="Legacy",
            min_size=60,
            max_size=100,
            max_copies=4,
            banned_cards=[]
        )

        # Act
        id_format = format_dao.insert_format(new_format)

        # Assert
        assert id_format == 1  # Premier format inséré doit avoir id=1

    def test_insert_multiple_formats(self, format_dao, clean_database):
        """Test l'insertion de plusieurs formats"""
        # Arrange
        format1 = Format(id_format=None, format_name="Standard", min_size=60, max_size=100,
                         max_copies=4, banned_cards=[])
        format2 = Format(id_format=None, format_name="Modern", min_size=60, max_size=100,
                         max_copies=4, banned_cards=[])
        format3 = Format(id_format=None, format_name="Commander", min_size=100, max_size=100,
                         max_copies=1, banned_cards=[])

        # Act
        id1 = format_dao.insert_format(format1)
        id2 = format_dao.insert_format(format2)
        id3 = format_dao.insert_format(format3)

        # Assert
        assert id1 != id2 != id3
        all_formats = format_dao.get_all_formats()
        assert all_formats is not None
        assert len(all_formats) == 3

    def test_get_all_formats_returns_none(self, clean_database, format_dao):
        # Given & act
        all_formats = format_dao.get_all_formats()
        assert all_formats is None

    def test_insert_format_with_one_banned_card(self, format_dao, clean_database,
                                                sample_card_in_db):
        """Test l'insertion d'un format avec une seule carte bannie"""
        # Arrange
        format_obj = Format(
            id_format=None,
            format_name="Vintage",
            min_size=60,
            max_size=100,
            max_copies=4,
            banned_cards=[sample_card_in_db]
        )

        # Act
        id_format = format_dao.insert_format(format_obj)

        # Assert
        inserted_format = format_dao.get_format_by_id(id_format)
        assert len(inserted_format.banned_cards) == 1
        assert inserted_format.banned_cards[0].id_card == sample_card_in_db.id_card
        assert inserted_format.banned_cards[0].card_name == "Test Card"

    def test_insert_format_edge_case_values(self, format_dao, clean_database):
        """Test l'insertion avec des valeurs limites"""
        # Arrange
        edge_format = Format(
            id_format=None,
            format_name="EdgeCase",
            min_size=1,      # minimal value
            max_size=9999,   # high value
            max_copies=99,   # strange value
            banned_cards=[]
        )

        # Act
        id_format = format_dao.insert_format(edge_format)

        # Assert
        inserted = format_dao.get_format_by_id(id_format)
        assert inserted.min_size == 1
        assert inserted.max_size == 9999
        assert inserted.max_copies == 99

    def test_insert_format_then_retrieve_by_name(self, format_dao, clean_database):
        # Arrange
        new_format = Format(id_format=None, format_name="Pioneer", min_size=60, max_size=100,
                            max_copies=4, banned_cards=[])

        # Act
        id_format = format_dao.insert_format(new_format)
        retrieved_format = format_dao.get_format_by_name("Pioneer")

        # Assert
        assert retrieved_format is not None
        assert retrieved_format.id_format == id_format
        assert retrieved_format.format_name == "Pioneer"

    def test_insert_format_special_characters_in_name(self, format_dao, clean_database):
        """Tests the insertion with special characters in the name"""
        # Arrange
        special_format = Format(
            id_format=None,
            format_name="Pauper-EDH",
            min_size=100,
            max_size=100,
            max_copies=1,
            banned_cards=[]
        )

        # Act
        id_format = format_dao.insert_format(special_format)

        # Assert
        assert id_format is not None
        assert isinstance(id_format, int)

        retrieved = format_dao.get_format_by_name("Pauper-EDH")
        assert retrieved is not None
        assert retrieved.id_format == id_format
        assert retrieved.format_name == "Pauper-EDH"
        assert retrieved.min_size == 100
        assert retrieved.max_size == 100
        assert retrieved.max_copies == 1

    def test_insert_format_with_nonexistent_banned_card(self, format_dao, clean_database):
        """Tests The insertion with a banned card which does not exist in the card database"""
        # Arrange
        from src.business_object.card import Card
        fake_card = Card(
            id_card=9999,  # non existing ID
            id_card_magic="fake123",
            card_name="Fake Card",
            mana_cost="{0}",
            mana_value=0,
            types=["Artifact"],
            supertypes=[],
            subtypes=[],
            text="",
            power="0",
            toughness="0"
        )

        bad_format = Format(
            id_format=None,
            format_name="BadFormat",
            min_size=60,
            max_size=100,
            max_copies=4,
            banned_cards=[fake_card]
        )

        # Act & Assert - Doit lever une exception (violation de clé étrangère)
        with pytest.raises(Exception):
            format_dao.insert_format(bad_format)

    def test_insert_format_invalid_size_constraints(self, format_dao, clean_database):
        """Test with  min_size > max_size"""
        with pytest.raises(ValueError):
            Format(
                id_format=None,
                format_name="InvalidSize",
                min_size=100,  # Bigger than max_size
                max_size=60,
                max_copies=4,
                banned_cards=[]
            )

    def test_delete_an_updated_format(self, format_dao, sample_format_with_banned, sample_card2,
                                      sample_card2_in_db, clean_database):
        """Test the insertion of a format, then its deletion"""
        # Given
        id_format = format_dao.insert_format(sample_format_with_banned)
        assert format_dao.get_format_by_id(id_format=id_format)  # Given a card in the database
        new_format = Format(id_format=id_format,
                            format_name="Modern Updated",
                            min_size=70,
                            max_size=110,
                            max_copies=3,
                            banned_cards=[sample_card2])
        # Act & assert (update)
        boolean = format_dao.update_format(deck_format=new_format)
        assert boolean is True  # if the update is successful
        retrieved_format_by_id = format_dao.get_format_by_id(id_format=id_format)
        retrieved_format_by_name = format_dao.get_format_by_name(format_name="Modern Updated")
        assert retrieved_format_by_id.id_format == new_format.id_format
        assert retrieved_format_by_name.id_format == new_format.id_format
        # Act & assert (delete)
        format_dao.delete_format(deck_format=new_format)
        deleted_format_retrieved = format_dao.get_format_by_id(id_format=id_format)
        assert deleted_format_retrieved is None

    def test_update_nonexisting_format(self, format_dao, sample_card):
        """Try to update a format that doesn't exist"""
        # Given
        new_format = Format(id_format=1687,
                            format_name="Modern Updated",
                            min_size=70,
                            max_size=110,
                            max_copies=3,
                            banned_cards=[sample_card])
        # act
        boolean = format_dao.update_format(deck_format=new_format)
        # assert
        assert boolean is False

    def test_get_nonexisting_format(self, clean_database, format_dao):
        # Given
        format1 = format_dao.get_format_by_id(id_format=222222222)
        format2 = format_dao.get_format_by_name(format_name="Format A4")
        # Assert
        assert format1 is None
        assert format2 is None
