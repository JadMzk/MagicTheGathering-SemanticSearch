"""Test implementation for FavoriteService."""
import pytest
from unittest.mock import MagicMock
from src.service.favorite_service import FavoriteService
from src.dao.favorite_dao import FavoriteDAO
from src.business_object.favorite import Favorite
from src.business_object.card import Card


@pytest.fixture
def service_test():
    favorite_dao_mock = MagicMock(spec=FavoriteDAO)
    favorite_service = FavoriteService(favorite_dao=favorite_dao_mock)
    return favorite_service, favorite_dao_mock


class TestFavoriteService:

    class TestAddCard:
        def test_add_card_success(self, service_test):
            favorite_service, dao = service_test
            dao.add_card.return_value = True

            result = favorite_service.add_card(id_user=1, id_card=101)
            assert result is True
            dao.add_card.assert_called_once_with(1, 101)

        def test_add_card_failure_exception(self, service_test):
            favorite_service, dao = service_test
            dao.add_card.side_effect = Exception("DB Error")

            result = favorite_service.add_card(id_user=1, id_card=101)
            assert result is False
            dao.add_card.assert_called_once_with(1, 101)

    class TestRemoveCard:
        def test_remove_card_success(self, service_test):
            favorite_service, dao = service_test
            dao.remove_card.return_value = True

            result = favorite_service.remove_card(id_user=1, id_card=101)
            assert result is True
            dao.remove_card.assert_called_once_with(1, 101)

        def test_remove_card_failure_exception(self, service_test):
            favorite_service, dao = service_test
            dao.remove_card.side_effect = Exception("DB Error")

            result = favorite_service.remove_card(id_user=1, id_card=101)
            assert result is False
            dao.remove_card.assert_called_once_with(1, 101)

    class TestListItems:
        def test_list_items_success(self, service_test):
            favorite_service, dao = service_test
            card1 = Card(id_card=1)
            card2 = Card(id_card=2)
            fav_obj = Favorite([card1, card2])
            dao.get_favorites_by_user.return_value = fav_obj

            result = favorite_service.list_items(id_user=1)
            assert result == fav_obj
            dao.get_favorites_by_user.assert_called_once_with(1)

        def test_list_items_failure_exception(self, service_test):
            favorite_service, dao = service_test
            dao.get_favorites_by_user.side_effect = Exception("DB Error")

            result = favorite_service.list_items(id_user=1)
            assert result is None
            dao.get_favorites_by_user.assert_called_once_with(1)
