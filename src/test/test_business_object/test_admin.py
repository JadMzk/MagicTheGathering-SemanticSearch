"""Test implementation for the class Admin."""
import pytest
from src.business_object.admin import Admin


@pytest.fixture
def admin():
    admin_test = Admin(id_user=1, username="Gaspard", hashed_password="fezgzgbrrg")
    return admin_test


class TestAdmin():
    def test_init_ok(self, admin):
        assert admin.id_user == 1
        assert admin.username == "Gaspard"
        assert admin.hashed_password == "fezgzgbrrg"
        assert admin.role == "Admin"

    def test_repr_ok(self, admin):
        assert repr(admin) == "<Admin Gaspard | id_user: 1>"

    def test_str_ok(self, admin):
        assert str(admin) == "The admin 'Gaspard' is registered with the ID 1."
