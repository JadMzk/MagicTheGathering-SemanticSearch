"""Test implementation for the class RegisteredUserDAO."""
from src.business_object.registered_user import RegisteredUser
from unittest.mock import MagicMock
from psycopg2 import OperationalError


class TestRegisteredUserDAO:

    def test_insert_user_ok(self, registered_user_dao, clean_database):
        """Test l'insertion réussie d'un utilisateur"""
        # GIVEN
        username = "testuser"
        role = "Player"
        hashed_password = "hashed_password_123"

        # WHEN
        new_user = registered_user_dao.insert_user(username, role, hashed_password)

        # THEN
        assert new_user is not None
        assert isinstance(new_user, RegisteredUser)
        assert new_user.username == username
        assert new_user.role == role
        assert new_user.hashed_password == hashed_password
        assert new_user.id_user is not None  # L'ID a été généré

    def test_insert_user_returns_correct_id(self, registered_user_dao, clean_database):
        """Test que l'insertion retourne un ID valide"""
        # GIVEN
        username = "user1"
        role = "admin"
        hashed_password = "hash123"

        # WHEN
        new_user = registered_user_dao.insert_user(username, role, hashed_password)

        # THEN
        assert new_user.id_user > 0
        # Vérifie que l'utilisateur existe bien en base
        retrieved_user = registered_user_dao.get_registereduser_by_id(new_user.id_user)
        assert retrieved_user is not None
        assert retrieved_user.username == username

    def test_insert_multiple_users(self, registered_user_dao, clean_database):
        """Test l'insertion de plusieurs utilisateurs"""
        # GIVEN
        users_data = [
            ("user1", "player", "hash1"),
            ("user2", "admin", "hash2"),
            ("user3", "player", "hash3")
        ]

        # WHEN
        created_users = []
        for username, role, hashed_password in users_data:
            user = registered_user_dao.insert_user(username, role, hashed_password)
            created_users.append(user)

        # THEN
        assert len(created_users) == 3
        all_users = registered_user_dao.list_users()
        assert all_users is not None
        assert len(all_users) == 3
        # Vérifie que les IDs sont uniques et séquentiels
        ids = [u.id_user for u in created_users]
        assert len(set(ids)) == 3  # Tous les IDs sont uniques

    def test_insert_user_with_admin_role(self, registered_user_dao, clean_database):
        """Test l'insertion d'un utilisateur avec le rôle admin"""
        # GIVEN
        username = "admin_user"
        role = "Admin"
        hashed_password = "secure_hash"

        # WHEN
        new_user = registered_user_dao.insert_user(username, role, hashed_password)

        # THEN
        assert new_user.role == role
        # Vérifie avec get_role
        retrieved_role = registered_user_dao.get_role(new_user.id_user)
        assert retrieved_role == role

    def test_insert_user_with_player_role(self, registered_user_dao, clean_database):
        """Test l'insertion d'un utilisateur avec le rôle player"""
        # GIVEN
        username = "player_user"
        role = "Player"
        hashed_password = "player_hash"
        # WHEN
        new_user = registered_user_dao.insert_user(username, role, hashed_password)
        # THEN
        assert new_user.role == role

    def test_insert_user_commit_on_success(self, registered_user_dao, clean_database):
        """Test que l'insertion commit bien les changements"""
        # GIVEN
        username = "commit_test"
        role = "player"
        hashed_password = "hash_commit"
        # WHEN
        new_user = registered_user_dao.insert_user(username, role, hashed_password)
        # THEN
        # Récupère l'utilisateur pour vérifier qu'il est bien persisté
        retrieved_user = registered_user_dao.get_registereduser_by_username(username)
        assert retrieved_user is not None
        assert retrieved_user.id_user == new_user.id_user
        assert retrieved_user.username == username

    def test_insert_user_with_special_characters_in_username(self, registered_user_dao,
                                                             clean_database):
        """Test l'insertion avec des caractères spéciaux dans le username"""
        # GIVEN
        username = "user_test-123"
        role = "player"
        hashed_password = "hash_special"

        # WHEN
        new_user = registered_user_dao.insert_user(username, role, hashed_password)

        # THEN
        assert new_user.username == username
        retrieved_user = registered_user_dao.get_registereduser_by_username(username)
        assert retrieved_user is not None

    def test_insert_user_with_long_password_hash(self, registered_user_dao, clean_database):
        """Test l'insertion avec un hash de mot de passe long"""
        # GIVEN
        username = "longpass_user"
        role = "player"
        # Simule un hash bcrypt typique
        hashed_password = "$2b$12$abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"

        # WHEN
        new_user = registered_user_dao.insert_user(username, role, hashed_password)

        # THEN
        assert new_user.hashed_password == hashed_password
        retrieved_user = registered_user_dao.get_registereduser_by_id(new_user.id_user)
        assert retrieved_user.hashed_password == hashed_password

    def test_insert_user_increments_id(self, registered_user_dao, clean_database):
        """Test que les IDs s'incrémentent correctement"""
        # GIVEN & WHEN
        user1 = registered_user_dao.insert_user("user1", "player", "hash1")
        user2 = registered_user_dao.insert_user("user2", "player", "hash2")
        user3 = registered_user_dao.insert_user("user3", "player", "hash3")

        # THEN
        assert user2.id_user == user1.id_user + 1
        assert user3.id_user == user2.id_user + 1

    def test_get_role_user(self, registered_user_dao, clean_database,
                           sample_registered_user_role):
        # given:
        registered_user1 = registered_user_dao.get_registereduser_by_username(
            username="ludo2ne_test"
            )
        registered_user2 = registered_user_dao.get_registereduser_by_id(
            id_user=sample_registered_user_role.id_user
            )
        assert isinstance(registered_user1, RegisteredUser)
        assert isinstance(registered_user2, RegisteredUser)
        assert registered_user1.id_user == registered_user2.id_user
        # act:
        users = registered_user_dao.list_users()
        assert registered_user_dao.get_role(users[0].id_user) == sample_registered_user_role.role

    def test_get_role_with_closed_connection(self, clean_database, db_connector_test,
                                             registered_user_dao):
        # given: Mock of the connexion
        mock_conn = MagicMock()
        mock_conn.cursor.side_effect = OperationalError("Connection closed")
        # Replaces temporarily the attribute `db_connector`
        original_db_connector = registered_user_dao.db_connector
        registered_user_dao.db_connector = MagicMock()
        registered_user_dao.db_connector.connection = mock_conn
        # act:
        result = registered_user_dao.get_role(id_user=1)
        # assert:
        assert result is None

        # back to the original
        registered_user_dao.db_connector = original_db_connector

    def test_get_registereduser_by_id_with_closed_connection(self, clean_database,
                                                             db_connector_test,
                                                             registered_user_dao):
        # given: Mock of the connexion
        mock_conn = MagicMock()
        mock_conn.cursor.side_effect = OperationalError("Connection closed")
        # Replaces temporarily the attribute `db_connector`
        original_db_connector = registered_user_dao.db_connector
        registered_user_dao.db_connector = MagicMock()
        registered_user_dao.db_connector.connection = mock_conn
        # act:
        registered_user1 = registered_user_dao.get_registereduser_by_id(id_user=1)
        registered_user2 = registered_user_dao.get_registereduser_by_username("ludo2ne")
        # assert:
        assert registered_user1 is None
        assert registered_user2 is None

        # back to the original
        registered_user_dao.db_connector = original_db_connector

    def test_list_users_closed_connexion(self, clean_database, db_connector_test,
                                         registered_user_dao):
        # given: Mock of the connexion
        mock_conn = MagicMock()
        mock_conn.cursor.side_effect = OperationalError("Connection closed")
        # Replaces temporarily the attribute `db_connector`
        original_db_connector = registered_user_dao.db_connector
        registered_user_dao.db_connector = MagicMock()
        registered_user_dao.db_connector.connection = mock_conn
        # act:
        result = registered_user_dao.list_users()
        # assert:
        assert result is None

        # back to the original
        registered_user_dao.db_connector = original_db_connector

    def test_update_password_ok(self, clean_database, db_connector_test,
                                registered_user_dao, sample_registered_user):
        # given & act:
        registered_user_dao.update_password(id_user=sample_registered_user.id_user,
                                            hashed_password="lalalallalala")
        updated_user = registered_user_dao.get_registereduser_by_id(sample_registered_user.id_user)
        # assert:
        assert updated_user.hashed_password == "lalalallalala"
