"""Test implementation for the class Player."""
import pytest
from src.business_object.player import Player


@pytest.fixture
def player():
    player_test = Player(id_user=13, username="Gaspard", hashed_password="vnronorev")
    return player_test


class TestPlayer():
    def test_init_ok(self, player):
        assert player.id_user == 13
        assert player.username == "Gaspard"
        assert player.hashed_password == "vnronorev"
        assert player.role == "Player"

    def test_repr_ok(self, player):
        assert repr(player) == "<Player Gaspard | id_user: 13>"

    def test_str_ok(self, player):
        assert str(player) == (
            f"The player 'Gaspard' is registered"
            f" with the ID 13."
        )
