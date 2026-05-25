"""Test implementation for the class FormatService."""
import pytest
from unittest.mock import MagicMock
from src.service.format_service import FormatService
from src.business_object.format import Format
from src.business_object.card import Card


@pytest.fixture
def service_test():
    format_dao_mock = MagicMock()
    format_service = FormatService(format_dao_mock)
    return format_service, format_dao_mock


@pytest.fixture
def sample_format_basic():
    return Format(
        id_format=1,
        format_name="Standard",
        min_size=60,
        max_size=100,
        max_copies=4,
        banned_cards=[]
    )


@pytest.fixture
def sample_format_with_banned_cards():
    banned_card = Card(id_card=42, card_name="Black Lotus")
    return Format(
        id_format=2,
        format_name="Modern",
        min_size=60,
        max_size=100,
        max_copies=4,
        banned_cards=[banned_card]
    )


class TestFormatService():
    class TestGetFormatById:
        def test_get_format_by_id_ok(self, service_test, sample_format_basic):
            format_service, format_dao_mock = service_test

            format_dao_mock.get_format_by_id.return_value = sample_format_basic
            result = format_service.get_format_by_id(1)

            assert result == sample_format_basic
            format_dao_mock.get_format_by_id.assert_called_once_with(1)

        def test_get_format_by_id_not_found(self, service_test):
            format_service, format_dao_mock = service_test

            format_dao_mock.get_format_by_id.return_value = None
            result = format_service.get_format_by_id(57)

            assert result is None
            format_dao_mock.get_format_by_id.assert_called_once_with(57)

        def test_get_format_by_id_invalid_type(self, service_test):
            format_service, _ = service_test

            with pytest.raises(TypeError) as exc_info:
                format_service.get_format_by_id("not_an_int")
            assert str(exc_info.value) == "Format ID must be an integer."

        def test_get_format_by_id_dao_error(self, service_test):
            format_service, format_dao_mock = service_test

            format_dao_mock.get_format_by_id.side_effect = Exception("DB error")
            result = format_service.get_format_by_id(1)

            assert result is None

    class TestGetAllFormats:
        def test_get_all_formats_ok(self, service_test, sample_format_basic):
            format_service, format_dao_mock = service_test
            formats = [sample_format_basic]
            format_dao_mock.get_all_formats.return_value = formats

            result = format_service.get_all_formats()

            assert result == formats
            assert len(result) == 1
            format_dao_mock.get_all_formats.assert_called_once()

        def test_get_all_formats_empty(self, service_test):
            format_service, format_dao_mock = service_test
            format_dao_mock.get_all_formats.return_value = None

            result = format_service.get_all_formats()

            assert result is None

        def test_get_all_formats_dao_error(self, service_test):
            format_service, format_dao_mock = service_test
            format_dao_mock.get_all_formats.side_effect = Exception("DB error")

            result = format_service.get_all_formats()

            assert result is None

    class TestGetFormatByName:
        def test_get_format_by_name_ok(self, service_test, sample_format_basic):
            format_service, format_dao_mock = service_test
            format_dao_mock.get_format_by_name.return_value = sample_format_basic

            result = format_service.get_format_by_name("Standard")

            assert result == sample_format_basic
            format_dao_mock.get_format_by_name.assert_called_once_with("Standard")

        def test_get_format_by_name_not_found(self, service_test):
            format_service, format_dao_mock = service_test
            format_dao_mock.get_format_by_name.return_value = None

            result = format_service.get_format_by_name("NonExistent")

            assert result is None

        def test_get_format_by_name_invalid_type(self, service_test):
            format_service, _ = service_test
            with pytest.raises(TypeError) as exc_info:
                format_service.get_format_by_name(123)
            assert "Format name must be a string" in str(exc_info.value)

        def test_get_format_by_name_dao_error(self, service_test):
            format_service, format_dao_mock = service_test
            format_dao_mock.get_format_by_name.side_effect = Exception("DB error")

            result = format_service.get_format_by_name("Standard")

            assert result is None

    class TestCreateFormat:
        def test_create_format_ok(self, service_test, sample_format_basic):
            format_service, format_dao_mock = service_test
            format_dao_mock.insert_format.return_value = 1

            result = format_service.create_format(sample_format_basic)

            assert result == 1
            format_dao_mock.insert_format.assert_called_once_with(sample_format_basic)

        def test_create_format_with_banned_cards(self, service_test,
                                                 sample_format_with_banned_cards):
            format_service, format_dao_mock = service_test
            format_dao_mock.insert_format.return_value = 2

            result = format_service.create_format(sample_format_with_banned_cards)

            assert result == 2
            format_dao_mock.insert_format.assert_called_once_with(sample_format_with_banned_cards)

        def test_create_format_invalid_type(self, service_test):
            format_service, _ = service_test
            with pytest.raises(TypeError) as exc_info:
                format_service.create_format("not_a_format")
            assert "Expected a Format object" in str(exc_info.value)

        def test_create_format_dao_error(self, service_test, sample_format_basic):
            format_service, format_dao_mock = service_test
            format_dao_mock.insert_format.side_effect = Exception("DB error")

            result = format_service.create_format(sample_format_basic)

            assert result is None

    class TestDeleteFormat:
        def test_delete_format_ok(self, service_test, sample_format_basic):
            format_service, format_dao_mock = service_test
            format_dao_mock.delete_format.return_value = None

            result = format_service.delete_format(sample_format_basic)

            assert result is True
            format_dao_mock.delete_format.assert_called_once_with(sample_format_basic)

        def test_delete_format_invalid_type(self, service_test):
            format_service, _ = service_test
            with pytest.raises(TypeError) as exc_info:
                format_service.delete_format("not_a_format")
            assert "Expected a Format object" in str(exc_info.value)

        def test_delete_format_dao_error(self, service_test, sample_format_basic):
            format_service, format_dao_mock = service_test
            format_dao_mock.delete_format.side_effect = Exception("DB error")

            result = format_service.delete_format(sample_format_basic)

            assert result is False

    class TestUpdateFormat:
        def test_update_format_ok(self, service_test):
            format_service, format_dao_mock = service_test
            existing_format = Format(
                id_format=1,
                format_name="Standard",
                min_size=60,
                max_size=100,
                max_copies=4,
                banned_cards=[]
            )

            updated_format = Format(
                id_format=1,
                format_name="Standard Updated",
                min_size=60,
                max_size=120,
                max_copies=4,
                banned_cards=[]
            )

            format_dao_mock.get_format_by_id.return_value = existing_format
            format_dao_mock.update_format.return_value = True

            result = format_service.update_format(updated_format)

            assert result is True
            format_dao_mock.update_format.assert_called_once_with(updated_format)

        def test_update_format_not_found(self, service_test):
            format_service, format_dao_mock = service_test

            updated_format = Format(
                id_format=999,
                format_name="NonExistent",
                min_size=60,
                max_size=100,
                max_copies=4,
                banned_cards=[]
            )
            format_dao_mock.get_format_by_id.return_value = None
            result = format_service.update_format(updated_format)

            assert result is False
            format_dao_mock.update_format.assert_not_called()

        def test_update_format_decrease_min_size(self, service_test):
            format_service, format_dao_mock = service_test
            existing_format = Format(
                id_format=1,
                format_name="Standard",
                min_size=60,
                max_size=100,
                max_copies=4,
                banned_cards=[]
            )

            updated_format = Format(
                id_format=1,
                format_name="Standard",
                min_size=40,
                max_size=100,
                max_copies=4,
                banned_cards=[]
            )
            format_dao_mock.get_format_by_id.return_value = existing_format

            with pytest.raises(ValueError) as exc_info:
                format_service.update_format(updated_format)
            assert "Cannot decrease the minimum deck size" in str(exc_info.value)

        def test_update_format_decrease_max_copies(self, service_test):
            format_service, format_dao_mock = service_test
            existing_format = Format(
                id_format=1,
                format_name="Standard",
                min_size=60,
                max_size=100,
                max_copies=4,
                banned_cards=[]
            )

            updated_format = Format(
                id_format=1,
                format_name="Standard",
                min_size=60,
                max_size=100,
                max_copies=2,  # Diminution interdite
                banned_cards=[]
            )
            format_dao_mock.get_format_by_id.return_value = existing_format

            with pytest.raises(ValueError) as exc_info:
                format_service.update_format(updated_format)
            assert "Cannot decrease the maximum number of card copies" in str(exc_info.value)

        def test_update_format_increase_min_size(self, service_test):
            format_service, format_dao_mock = service_test
            existing_format = Format(
                id_format=1,
                format_name="Standard",
                min_size=60,
                max_size=100,
                max_copies=4,
                banned_cards=[]
            )

            updated_format = Format(
                id_format=1,
                format_name="Standard",
                min_size=80,  # Augmentation OK
                max_size=100,
                max_copies=4,
                banned_cards=[]
            )

            format_dao_mock.get_format_by_id.return_value = existing_format
            format_dao_mock.update_format.return_value = True

            result = format_service.update_format(updated_format)

            assert result is True

        def test_update_format_add_banned_cards(self, service_test):
            format_service, format_dao_mock = service_test
            existing_format = Format(
                id_format=1,
                format_name="Standard",
                min_size=60,
                max_size=100,
                max_copies=4,
                banned_cards=[]
            )

            banned_card = Card(id_card=42, card_name="Oko, Thief of Crowns")
            updated_format = Format(
                id_format=1,
                format_name="Standard",
                min_size=60,
                max_size=100,
                max_copies=4,
                banned_cards=[banned_card]
            )
            format_dao_mock.get_format_by_id.return_value = existing_format
            format_dao_mock.update_format.return_value = True
            result = format_service.update_format(updated_format)

            assert result is True

        def test_update_format_invalid_type(self, service_test):
            format_service, _ = service_test
            """Test avec un objet non-Format"""
            with pytest.raises(TypeError) as exc_info:
                format_service.update_format("not_a_format")
            assert "Expected a Format object" in str(exc_info.value)

        def test_update_format_dao_error(self, service_test):
            format_service, format_dao_mock = service_test
            existing_format = Format(
                id_format=1,
                format_name="Standard",
                min_size=60,
                max_size=100,
                max_copies=4,
                banned_cards=[]
            )

            updated_format = Format(
                id_format=1,
                format_name="Standard Updated",
                min_size=60,
                max_size=100,
                max_copies=4,
                banned_cards=[]
            )

            format_dao_mock.get_format_by_id.return_value = existing_format
            format_dao_mock.update_format.side_effect = Exception("DB error")
            result = format_service.update_format(updated_format)

            assert result is False
