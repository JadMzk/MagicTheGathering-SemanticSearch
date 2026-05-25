"""Test implementation for the class RegisteredUserService."""
import pytest
from unittest.mock import MagicMock
from src.service.registered_user_service import RegisteredUserService
from src.business_object.player import Player
from src.business_object.admin import Admin
import bcrypt


@pytest.fixture
def service_test():
    dao = MagicMock()
    service = RegisteredUserService(dao)
    return service, dao


class TestRegisteredUserService:

    class TestSignUp:
        def test_sign_up_ok(self, service_test):
            service, dao = service_test

            dao.get_registereduser_by_username.return_value = None
            new_player = Player(id_user=10, username="new_player", hashed_password="hashed")
            dao.insert_user.return_value = new_player

            result = service.sign_up("new_player", "password123")

            assert result == new_player
            dao.get_registereduser_by_username.assert_called_once_with("new_player")
            assert dao.insert_user.call_count == 1
            call_args = dao.insert_user.call_args[1]
            assert call_args['username'] == "new_player"
            assert call_args['role'] == "Player"
            assert 'hashed_password' in call_args
            assert call_args['hashed_password'] != "password123"

        def test_sign_up_invalid_type_username(self, service_test):
            service, _ = service_test

            with pytest.raises(TypeError) as exc_info:
                service.sign_up(123, "password")
            assert str(exc_info.value) == "Username and password must be strings."

        def test_sign_up_invalid_type_password(self, service_test):
            service, _ = service_test

            with pytest.raises(TypeError) as exc_info:
                service.sign_up("username", 123)
            assert str(exc_info.value) == "Username and password must be strings."

        def test_sign_up_empty_username(self, service_test):
            service, _ = service_test

            with pytest.raises(ValueError) as exc_info:
                service.sign_up("", "password")
            assert str(exc_info.value) == "Username and password cannot be empty."

        def test_sign_up_empty_password(self, service_test):
            service, _ = service_test

            with pytest.raises(ValueError) as exc_info:
                service.sign_up("username", "")
            assert str(exc_info.value) == "Username and password cannot be empty."

        def test_sign_up_username_taken(self, service_test):
            service, dao = service_test

            existing_user = Player(id_user=5, username="existing", hashed_password="hash")
            dao.get_registereduser_by_username.return_value = existing_user

            with pytest.raises(ValueError) as exc_info:
                service.sign_up("existing", "password")
            assert str(exc_info.value) == "Username 'existing' is already taken."

    class TestInsertUser:
        def test_insert_user_ok(self, service_test):
            service, dao = service_test

            new_user = Player(id_user=10, username="new_user", hashed_password="hashed")
            dao.insert_user.return_value = new_user

            result = service.insert_user("new_user", "password123", "Player")

            assert result == new_user
            assert dao.insert_user.call_count == 1
            call_args = dao.insert_user.call_args[1]
            assert call_args['username'] == "new_user"
            assert call_args['role'] == "Player"
            # Verify password was hashed with bcrypt
            assert bcrypt.checkpw(
                "password123".encode('utf-8'),
                call_args['hashed_password'].encode('utf-8')
            )

        def test_insert_user_admin(self, service_test):
            service, dao = service_test

            new_admin = Admin(id_user=11, username="new_admin", hashed_password="hashed")
            dao.insert_user.return_value = new_admin

            result = service.insert_user("new_admin", "admin_pass", "Admin")

            assert result == new_admin
            call_args = dao.insert_user.call_args[1]
            assert call_args['role'] == "Admin"

    class TestDeleteUser:
        def test_delete_user_ok(self, service_test):
            service, dao = service_test

            dao.delete_user.return_value = None

            service.delete_user(10)

            dao.delete_user.assert_called_once_with(10)

    class TestGetUserById:
        def test_get_user_by_id_ok(self, service_test):
            service, dao = service_test

            user = Player(id_user=10, username="player", hashed_password="hash")
            dao.get_registereduser_by_id.return_value = user

            result = service.get_user_by_id(10)

            assert result == user
            dao.get_registereduser_by_id.assert_called_once_with(10)

        def test_get_user_by_id_not_found(self, service_test):
            service, dao = service_test

            dao.get_registereduser_by_id.return_value = None

            result = service.get_user_by_id(99)

            assert result is None

    class TestGetUserByUsername:
        def test_get_user_by_username_ok(self, service_test):
            service, dao = service_test

            user = Player(id_user=10, username="player", hashed_password="hash")
            dao.get_registereduser_by_username.return_value = user

            result = service.get_user_by_username("player")

            assert result == user
            dao.get_registereduser_by_username.assert_called_once_with("player")

        def test_get_user_by_username_not_found(self, service_test):
            service, dao = service_test

            dao.get_registereduser_by_username.return_value = None

            result = service.get_user_by_username("nonexistent")

            assert result is None

    class TestListUsers:
        def test_list_users_ok(self, service_test):
            service, dao = service_test

            users = [
                Player(id_user=1, username="player1", hashed_password="hash1"),
                Admin(id_user=2, username="admin1", hashed_password="hash2")
            ]
            dao.list_users.return_value = users

            result = service.list_users()

            assert len(result) == 2
            assert result == users
            dao.list_users.assert_called_once()

        def test_list_users_empty(self, service_test):
            service, dao = service_test

            dao.list_users.return_value = None

            result = service.list_users()

            assert result is None

    class TestUpdatePassword:
        def test_update_password_ok(self, service_test):
            service, dao = service_test

            dao.update_password.return_value = None

            service.update_password(10, "new_password123")

            assert dao.update_password.call_count == 1
            call_args = dao.update_password.call_args[0]
            assert call_args[0] == 10
            # Verify new password was hashed
            assert bcrypt.checkpw(
                "new_password123".encode('utf-8'),
                call_args[1].encode('utf-8')
            )

    class TestAuthenticate:
        def test_authenticate_ok(self, service_test):
            service, dao = service_test

            password = "correct_password"
            hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            user = Player(id_user=10, username="player", hashed_password=hashed)
            dao.get_registereduser_by_username.return_value = user

            result = service.authenticate("player", password)

            assert result is True
            dao.get_registereduser_by_username.assert_called_once_with("player")

        def test_authenticate_wrong_password(self, service_test):
            service, dao = service_test

            hashed = bcrypt.hashpw("correct_password".encode('utf-8'),
                                   bcrypt.gensalt()).decode('utf-8')
            user = Player(id_user=10, username="player", hashed_password=hashed)
            dao.get_registereduser_by_username.return_value = user

            result = service.authenticate("player", "wrong_password")

            assert result is False

        def test_authenticate_user_not_found(self, service_test):
            service, dao = service_test

            dao.get_registereduser_by_username.return_value = None

            result = service.authenticate("nonexistent", "password")

            assert result is False

        def test_authenticate_invalid_hash(self, service_test):
            service, dao = service_test

            user = Player(id_user=10, username="player", hashed_password="invalid_hash")
            dao.get_registereduser_by_username.return_value = user

            result = service.authenticate("player", "password")

            assert result is False

    class TestLogin:
        def test_login_ok(self, service_test):
            service, dao = service_test

            password = "correct_password"
            hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            user = Player(id_user=10, username="player", hashed_password=hashed)
            dao.get_registereduser_by_username.return_value = user

            token = service.login("player", password)

            assert token is not None
            assert isinstance(token, str)
            assert len(token) > 0
            assert token in service.sessions
            assert service.sessions[token] == 10

        def test_login_wrong_password(self, service_test):
            service, dao = service_test

            hashed = bcrypt.hashpw("correct_password".encode('utf-8'),
                                   bcrypt.gensalt()).decode('utf-8')
            user = Player(id_user=10, username="player", hashed_password=hashed)
            dao.get_registereduser_by_username.return_value = user

            token = service.login("player", "wrong_password")

            assert token is None
            assert len(service.sessions) == 0

        def test_login_user_not_found(self, service_test):
            service, dao = service_test

            dao.get_registereduser_by_username.return_value = None

            token = service.login("nonexistent", "password")

            assert token is None

    class TestLogout:
        def test_logout_ok(self, service_test):
            service, dao = service_test
            test_token = "test-token-123"
            service.sessions[test_token] = 10

            result = service.logout(test_token)

            assert result is True
            assert test_token not in service.sessions

        def test_logout_invalid_token(self, service_test):
            service, dao = service_test

            result = service.logout("invalid-token")

            assert result is False

    class TestGetRole:
        def test_get_role_ok(self, service_test):
            service, dao = service_test

            dao.get_role.return_value = "Player"

            result = service.get_role(10)

            assert result == "Player"
            dao.get_role.assert_called_once_with(10)

        def test_get_role_not_found(self, service_test):
            service, dao = service_test

            dao.get_role.return_value = None

            result = service.get_role(99)

            assert result is None

    class TestGetUserByToken:
        def test_get_user_by_token_ok(self, service_test):
            service, dao = service_test

            # Create a session
            test_token = "test-token-123"
            service.sessions[test_token] = 10

            user = Player(id_user=10, username="player", hashed_password="hash")
            dao.get_registereduser_by_id.return_value = user

            result = service.get_user_by_token(test_token)

            assert result == user
            dao.get_registereduser_by_id.assert_called_once_with(10)

        def test_get_user_by_token_invalid_token(self, service_test):
            service, dao = service_test

            result = service.get_user_by_token("invalid-token")

            assert result is None
            dao.get_registereduser_by_id.assert_not_called()

    class TestIsAuthenticated:
        def test_is_authenticated_ok(self, service_test):
            service, dao = service_test

            test_token = "test-token-123"
            service.sessions[test_token] = 10

            result = service.is_authenticated(test_token)

            assert result is True

        def test_is_authenticated_invalid_token(self, service_test):
            service, dao = service_test

            result = service.is_authenticated("invalid-token")

            assert result is False
