"""Test implementation for the class RegisteredUser."""
import pytest
from src.business_object.registered_user import RegisteredUser


@pytest.fixture
def registered_user():
    registered_user_test = RegisteredUser(id_user=5, username="Gaspard",
                                          hashed_password="jivrnez,oo")
    return registered_user_test


class TestRegisteredUser():
    def test_init_ok(self, registered_user):
        assert registered_user.id_user == 5
        assert registered_user.username == "Gaspard"
        assert registered_user.hashed_password == "jivrnez,oo"
        assert registered_user.role == "RegisteredUser"

    def test_init_username_not_str(self):
        with pytest.raises(TypeError) as exc_info:
            RegisteredUser(id_user=1, username=123, hashed_password="hash")
        assert str(exc_info.value) == "username should be a string."

    def test_init_password_not_str(self):
        with pytest.raises(TypeError) as exc_info:
            RegisteredUser(id_user=1, username="Gaspard", hashed_password=123)
        assert str(exc_info.value) == "hashed_password should be a string."

    def test_repr(self, registered_user):
        assert repr(registered_user) == "<RegisteredUser: Gaspard | id_user: 5>"

    def test_str(self, registered_user):
        assert str(registered_user) == "The user 'Gaspard' is registered with the ID 5."
