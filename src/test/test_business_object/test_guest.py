"""Test implementation for the class Guest."""
import pytest
from src.business_object.guest import Guest


@pytest.fixture
def guest():
    guest_test = Guest(id_session=138)
    return guest_test


class TestGuest():
    def test_init_ok(self, guest):
        assert guest.id_user is None
        assert guest.id_session == 138
        assert guest.role == "Guest"

    def test_init_error_id_session_not_str(self):
        with pytest.raises(TypeError) as exc_info:
            Guest(Guest(id_session="139"))
        assert str(exc_info.value) == "id_session must be a integer."

    def test_repr(self, guest):
        assert repr(guest) == "<Guest: Id session: 138 >"

    def test_str(self, guest):
        assert str(guest) == "Guest user (read-only)"
