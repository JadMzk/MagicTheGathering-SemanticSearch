import pytest
from src.business_object.user import User


class ConcreteUser(User):
    def __str__(self):
        return "string"

    def __repr__(self):
        return "repr"


class TestUser:
    def test_init_default_values(self):
        user_default = ConcreteUser(None)
        assert user_default.id_user is None

    def test_init_ok(self):
        user = ConcreteUser(72)
        assert user.id_user == 72

    def test_init_error_invalid_type(self):
        with pytest.raises(TypeError) as exc_info:
            ConcreteUser(id_user="abc")
        assert str(exc_info.value) == "id_user should be an integer."
