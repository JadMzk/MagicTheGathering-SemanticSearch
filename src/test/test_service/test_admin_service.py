"""Test implementation for the class AdminService."""
import pytest
from unittest.mock import MagicMock
from src.service.admin_service import AdminService
from src.service.registered_user_service import RegisteredUserService
from src.business_object.admin import Admin
from src.business_object.card import Card
from src.business_object.player import Player


@pytest.fixture
def service_test():
    """Fixture for AdminService with all dependencies mocked."""
    admin = Admin(id_user=1, username="admin_user", hashed_password="hashed_pwd")
    registered_user_service_mock = MagicMock(spec=RegisteredUserService)
    card_dao_mock = MagicMock()
    format_dao_mock = MagicMock()

    service = AdminService(
        admin=admin,
        registered_user_service=registered_user_service_mock,
        card_dao=card_dao_mock,
        format_dao=format_dao_mock
    )

    return service, registered_user_service_mock, card_dao_mock, format_dao_mock


@pytest.fixture
def non_admin_service():
    """Fixture for AdminService with a non-admin user."""
    non_admin = Admin(id_user=2, username="regular_player", hashed_password="hashed_pwd")
    non_admin.role = "player"
    registered_user_service_mock = MagicMock(spec=RegisteredUserService)
    card_dao_mock = MagicMock()
    format_dao_mock = MagicMock()

    service = AdminService(
        admin=non_admin,
        registered_user_service=registered_user_service_mock,
        card_dao=card_dao_mock,
        format_dao=format_dao_mock
    )

    return service, registered_user_service_mock, card_dao_mock, format_dao_mock


class TestAdminService:

    class TestCreateUser:
        def test_create_user_ok(self, service_test):
            service, registered_user_service, _, _ = service_test
            registered_user_service.get_user_by_username.return_value = None
            new_user = Player(id_user=10, username="new_player", hashed_password="hashed")
            registered_user_service.insert_user.return_value = new_user

            result = service.create_user("new_player", "password123", "Player")

            assert result == new_user
            registered_user_service.get_user_by_username.assert_called_once_with("new_player")
            registered_user_service.insert_user.assert_called_once_with(
                username="new_player",
                password="password123",
                role="Player"
            )

        def test_create_admin_ok(self, service_test):
            service, registered_user_service, _, _ = service_test
            registered_user_service.get_user_by_username.return_value = None
            new_admin = Admin(id_user=11, username="new_admin", hashed_password="hashed")
            registered_user_service.insert_user.return_value = new_admin

            result = service.create_user("new_admin", "password456", "Admin")

            assert result == new_admin
            registered_user_service.insert_user.assert_called_once_with(
                username="new_admin",
                password="password456",
                role="Admin"
            )

        def test_create_user_invalid_type(self, service_test):
            service, *_ = service_test
            with pytest.raises(TypeError):
                service.create_user(123, "password", "Player")
            with pytest.raises(TypeError):
                service.create_user("username", None, "Player")
            with pytest.raises(TypeError):
                service.create_user("username", "password", 123)

        def test_create_user_not_admin(self, non_admin_service):
            service, *_ = non_admin_service
            with pytest.raises(ValueError, match="Only an admin can create users"):
                service.create_user("new_player", "password", "Player")

        def test_create_user_invalid_role(self, service_test):
            service, *_ = service_test
            with pytest.raises(ValueError, match="Role must be 'Player' or 'Admin'"):
                service.create_user("new_player", "password", "SuperUser")

        def test_create_user_username_taken(self, service_test):
            service, registered_user_service, *_ = service_test
            existing_user = Player(id_user=5, username="existing", hashed_password="hash")
            registered_user_service.get_user_by_username.return_value = existing_user

            with pytest.raises(ValueError, match="Username 'existing' is already taken"):
                service.create_user("existing", "password", "Player")

        def test_create_user_insert_fails(self, service_test):
            service, registered_user_service, *_ = service_test
            registered_user_service.get_user_by_username.return_value = None
            registered_user_service.insert_user.side_effect = Exception("DB Error")

            with pytest.raises(RuntimeError, match="Failed to create user: DB Error"):
                service.create_user("new_player", "password", "Player")

    class TestDeleteUser:
        def test_delete_user_ok(self, service_test):
            service, registered_user_service, *_ = service_test
            user = Player(id_user=10, username="to_delete", hashed_password="hash")
            registered_user_service.get_user_by_id.return_value = user

            service.delete_user(10)

            registered_user_service.get_user_by_id.assert_called_once_with(10)
            registered_user_service.delete_user.assert_called_once_with(10)

        def test_delete_user_invalid_type(self, service_test):
            service, *_ = service_test
            with pytest.raises(TypeError, match="id_user must be an integer"):
                service.delete_user("not_an_int")

        def test_delete_user_not_found(self, service_test):
            service, registered_user_service, *_ = service_test
            registered_user_service.get_user_by_id.return_value = None

            with pytest.raises(ValueError, match="No user found with id 99"):
                service.delete_user(99)

        def test_delete_user_dao_fails(self, service_test):
            service, registered_user_service, *_ = service_test
            user = Player(id_user=10, username="to_delete", hashed_password="hash")
            registered_user_service.get_user_by_id.return_value = user
            registered_user_service.delete_user.side_effect = Exception("DB Error")

            with pytest.raises(RuntimeError, match="Failed to delete user: DB Error"):
                service.delete_user(10)

    class TestGetUserById:
        def test_get_user_by_id_ok(self, service_test):
            service, registered_user_service, *_ = service_test
            user = Player(id_user=10, username="found_user", hashed_password="hash")
            registered_user_service.get_user_by_id.return_value = user

            result = service.get_user_by_id(10)

            assert result == user
            registered_user_service.get_user_by_id.assert_called_once_with(10)

        def test_get_user_by_id_invalid_type(self, service_test):
            service, *_ = service_test
            with pytest.raises(TypeError, match="id_user must be an integer"):
                service.get_user_by_id("not_an_int")

        def test_get_user_by_id_not_found(self, service_test):
            service, registered_user_service, *_ = service_test
            registered_user_service.get_user_by_id.return_value = None

            with pytest.raises(LookupError, match="No user found with id 99"):
                service.get_user_by_id(99)

    class TestGetUserRole:
        def test_get_user_role_ok(self, service_test):
            service, registered_user_service, *_ = service_test
            registered_user_service.get_role.return_value = "Player"

            result = service.get_user_role(10)

            assert result == "Player"
            registered_user_service.get_role.assert_called_once_with(10)

        def test_get_user_role_invalid_type(self, service_test):
            service, *_ = service_test
            with pytest.raises(TypeError, match="id_user must be an integer"):
                service.get_user_role("not_an_int")

        def test_get_user_role_not_found(self, service_test):
            service, registered_user_service, *_ = service_test
            registered_user_service.get_role.return_value = None

            with pytest.raises(LookupError, match="No role found for user id 99"):
                service.get_user_role(99)

    class TestListUsers:
        def test_list_users_ok(self, service_test):
            service, registered_user_service, *_ = service_test
            users = [
                Player(id_user=1, username="player1", hashed_password="hash1"),
                Admin(id_user=2, username="admin1", hashed_password="hash2")
            ]
            registered_user_service.list_users.return_value = users

            result = service.list_users()

            assert result == users
            registered_user_service.list_users.assert_called_once()

        def test_list_users_empty(self, service_test):
            service, registered_user_service, *_ = service_test
            registered_user_service.list_users.return_value = []

            with pytest.raises(LookupError, match="No users found in the system"):
                service.list_users()

    class TestAddCard:
        def test_add_card_ok(self, service_test):
            service, _, card_dao, _ = service_test
            card = Card(id_card=1, card_name="New Card")

            service.add_card(card)

            card_dao.insert_card.assert_called_once_with(card)

        def test_add_card_invalid_type(self, service_test):
            service, _, _, _ = service_test
            with pytest.raises(TypeError, match="Expected a Card instance"):
                service.add_card("not_a_card")

        def test_add_card_dao_fails(self, service_test):
            service, _, card_dao, _ = service_test
            card = Card(id_card=1, card_name="New Card")
            card_dao.insert_card.side_effect = Exception("DB Error")

            with pytest.raises(RuntimeError, match="Failed to add card: DB Error"):
                service.add_card(card)

    class TestRemoveCard:
        def test_remove_card_ok(self, service_test):
            service, _, card_dao, _ = service_test
            card = Card(id_card=5, card_name="Card to Remove")
            card_dao.get_by_parameter.return_value = [card]

            service.remove_card(5)

            card_dao.get_by_parameter.assert_called_once_with("id_card", 5)
            card_dao.delete_card.assert_called_once_with(5)

        def test_remove_card_invalid_type(self, service_test):
            service, _, _, _ = service_test
            with pytest.raises(TypeError, match="card_id must be an integer"):
                service.remove_card("not_an_int")

        def test_remove_card_not_found(self, service_test):
            service, _, card_dao, _ = service_test
            card_dao.get_by_parameter.return_value = []

            with pytest.raises(LookupError, match="No card found with id 99"):
                service.remove_card(99)

        def test_remove_card_dao_fails(self, service_test):
            service, _, card_dao, _ = service_test
            card = Card(id_card=5, card_name="Card to Remove")
            card_dao.get_by_parameter.return_value = [card]
            card_dao.delete_card.side_effect = Exception("DB Error")

            with pytest.raises(RuntimeError, match="Failed to remove card: DB Error"):
                service.remove_card(5)
