"""Test implementation for the class FavoriteDAO."""
from src.business_object.collection import Collection


class TestFavoriteDAO:

    def test_add_favorite(self, favorite_dao, clean_database, sample_registered_user,
                          sample_card_in_db):
        """Test l'ajout d'une carte aux favoris"""
        # Act
        favorite_dao.add_card(sample_registered_user.id_user, sample_card_in_db.id_card)

        # Assert
        favorites = favorite_dao.get_favorites_by_user(sample_registered_user.id_user)
        assert favorites is not None
        assert len(favorites._cards) == 1
        assert favorites._cards[0].id_card == sample_card_in_db.id_card
        assert favorites._cards[0].card_name == "Test Card"

    def test_add_multiple_favorites(self, favorite_dao, clean_database,
                                    sample_registered_user, sample_card_in_db, sample_card2_in_db):
        """Test l'ajout de plusieurs cartes aux favoris"""
        # Act
        favorite_dao.add_card(sample_registered_user.id_user, sample_card_in_db.id_card)
        favorite_dao.add_card(sample_registered_user.id_user, sample_card2_in_db.id_card)

        # Assert
        favorites = favorite_dao.get_favorites_by_user(sample_registered_user.id_user)
        assert favorites is not None
        assert len(favorites._cards) == 2

    def test_add_favorite_again(self, favorite_dao, clean_database, sample_registered_user,
                                sample_card_in_db):
        # Given
        boolean = favorite_dao.add_card(sample_registered_user.id_user, sample_card_in_db.id_card)
        assert boolean is True  # favorite added
        # Act (add the same card to favorites)
        boolean2 = favorite_dao.add_card(sample_registered_user.id_user, sample_card_in_db.id_card)
        # Assert
        assert boolean2 is False

    def test_remove_favorite(self, favorite_dao, clean_database, sample_registered_user,
                             sample_card_in_db):
        """Test la suppression d'une carte des favoris"""
        # Arrange
        favorite_dao.add_card(sample_registered_user.id_user, sample_card_in_db.id_card)

        # Act
        favorite_dao.remove_card(sample_registered_user.id_user, sample_card_in_db.id_card)

        # Assert
        favorites = favorite_dao.get_favorites_by_user(sample_registered_user.id_user)
        assert favorites is None

    def test_remove_one_favorite_keeps_others(self, favorite_dao, clean_database,
                                              sample_registered_user, sample_card_in_db,
                                              sample_card2_in_db):
        """Test que la suppression d'un favori n'affecte pas les autres"""
        # Arrange
        favorite_dao.add_card(sample_registered_user.id_user, sample_card_in_db.id_card)
        favorite_dao.add_card(sample_registered_user.id_user, sample_card2_in_db.id_card)

        # Act
        favorite_dao.remove_card(sample_registered_user.id_user, sample_card_in_db.id_card)

        # Assert
        favorites = favorite_dao.get_favorites_by_user(sample_registered_user.id_user)
        assert favorites is not None
        assert len(favorites._cards) == 1
        assert favorites._cards[0].id_card == sample_card2_in_db.id_card

    def test_get_favorites_by_user_empty(self, favorite_dao, clean_database,
                                         sample_registered_user):
        """Test quand l'utilisateur n'a aucun favori"""
        # Act
        favorites = favorite_dao.get_favorites_by_user(sample_registered_user.id_user)

        # Assert
        assert favorites is None

    def test_get_favorites_by_user_returns_collection(self, favorite_dao, clean_database,
                                                      sample_registered_user, sample_card_in_db):
        """Test que la méthode retourne bien une Collection"""
        # Arrange
        favorite_dao.add_card(sample_registered_user.id_user, sample_card_in_db.id_card)

        # Act
        favorites = favorite_dao.get_favorites_by_user(sample_registered_user.id_user)

        # Assert
        assert isinstance(favorites, Collection)

    def test_get_favorites_nonexistent_user(self, favorite_dao, clean_database):
        """Test avec un utilisateur qui n'existe pas"""
        # Act
        favorites = favorite_dao.get_favorites_by_user(999)

        # Assert
        assert favorites is None

    def test_remove_nonexistent_favorite(self, favorite_dao, clean_database, sample_registered_user,
                                         sample_card2_in_db, sample_card_in_db, sample_card):
        """Test la suppression d'un favori qui n'existe pas (ne doit pas lever d'erreur)"""
        # Given
        boolean = favorite_dao.add_card(sample_registered_user.id_user, sample_card_in_db.id_card)
        assert boolean is True
        # Act (try to remove another card)
        favorite_dao.remove_card(sample_registered_user.id_user, sample_card2_in_db.id_card)

        # Vérifie que rien n'a changé
        favorites = favorite_dao.get_favorites_by_user(sample_registered_user.id_user)
        assert favorites._cards[0] == sample_card
