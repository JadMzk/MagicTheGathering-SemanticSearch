"""Test implementation for the class SearchEngine."""
import pytest
from unittest.mock import MagicMock, patch
from src.service.search_engine import SearchEngine
from src.business_object.card import Card


@pytest.fixture
def service_test():
    service = SearchEngine()
    service.dao = MagicMock()
    return service


class TestSearchEngine:
    class TestSearchById:
        def test_search_by_id_ok(self, service_test):

            card1 = Card(id_card=1, card_name="Test Card")
            service_test.dao.get_by_parameter.return_value = [card1]

            result = service_test.search_by_id(1)

            assert result == card1
            service_test.dao.get_by_parameter.assert_called_once_with("id_card", 1)

        def test_search_by_id_not_found(self, service_test):
            service_test.dao.get_by_parameter.return_value = []

            result = service_test.search_by_id(34)

            assert result is None
            service_test.dao.get_by_parameter.assert_called_once_with("id_card", 34)

        def test_search_by_id_dao_error(self, service_test):
            service_test.dao.get_by_parameter.side_effect = Exception("DB Error")

            result = service_test.search_by_id(1)

            assert result is None

    class TestSearchByName:
        def test_search_by_name_ok(self, service_test):
            card = Card(id_card=1, card_name="Claire la goat")
            service_test.dao.get_by_parameter.return_value = [card]

            result = service_test.search_by_name("Claire la goat")

            assert result == card
            service_test.dao.get_by_parameter.assert_called_once_with("card_name", "Claire la goat")

        def test_search_by_name_not_found(self, service_test):
            service_test.dao.get_by_parameter.return_value = []

            result = service_test.search_by_name("Nonexistent Card")

            assert result is None

        def test_search_by_name_none_result(self, service_test):
            service_test.dao.get_by_parameter.return_value = None

            result = service_test.search_by_name("Test")

            assert result is None

        def test_search_by_name_dao_error(self, service_test):
            service_test.dao.get_by_parameter.side_effect = Exception("DB Error")

            result = service_test.search_by_name("TestCard")

            assert result is None

    class TestFilterCards:
        def test_filter_cards_ok(self, service_test):
            cards = [
                Card(id_card=1, card_name="Card1", types=["Creature"]),
                Card(id_card=2, card_name="Card2", types=["Creature"])
            ]
            service_test.dao.get_by_parameter.return_value = cards

            result = service_test.filter_cards("card_type", "Creature")

            assert len(result) == 2
            assert result == cards
            service_test.dao.get_by_parameter.assert_called_once_with("card_type", "Creature")

        def test_filter_cards_invalid_parameter_type(self, service_test):
            with pytest.raises(TypeError) as exc_info:
                service_test.filter_cards(23, "value")
            assert str(exc_info.value) == "Parameter name must be a string."

        def test_filter_cards_none_value(self, service_test):
            with pytest.raises(ValueError) as exc_info:
                service_test.filter_cards("card_type", None)
            assert str(exc_info.value) == "A value must be provided for filtering"

        def test_filter_cards_not_found(self, service_test):
            service_test.dao.get_by_parameter.return_value = []

            result = service_test.filter_cards("card_type", "Planeswalker")

            assert result == []

        def test_filter_cards_dao_error(self, service_test):
            service_test.dao.get_by_parameter.side_effect = Exception("DB Error")

            result = service_test.filter_cards("card_type", "Creature")

            assert result is None

    class TestSemanticSearchDescription:
        @patch('src.service.search_engine.u.embedding')
        def test_semantic_search_ok(self, mock_embedding, service_test):

            mock_vector = [0.1, 0.2, 0.3]
            mock_embedding.return_value = mock_vector

            cards = [
                Card(id_card=1, card_name="Card1"),
                Card(id_card=2, card_name="Card2")
            ]
            service_test.dao.find_by_embedding.return_value = cards

            result = service_test.semantic_search_description("powerful creature", nb=5)

            assert len(result) == 2
            assert result == cards
            mock_embedding.assert_called_once_with("powerful creature")
            service_test.dao.find_by_embedding.assert_called_once_with(
                mock_vector, 5, embedding_type="general"
            )

        @patch('src.service.search_engine.u.embedding')
        def test_semantic_search_with_embedding_type(self, mock_embedding, service_test):
            mock_vector = [0.1, 0.2, 0.3]
            mock_embedding.return_value = mock_vector

            cards = [Card(id_card=1, card_name="Card1")]
            service_test.dao.find_by_embedding.return_value = cards

            result = service_test.semantic_search_description(
                "flying creature",
                nb=3,
                embedding_type="specialized"
            )

            assert len(result) == 1
            service_test.dao.find_by_embedding.assert_called_once_with(
                mock_vector, 3, embedding_type="specialized"
            )

        @patch('src.service.search_engine.u.embedding')
        def test_semantic_search_no_results(self, mock_embedding, service_test):

            mock_vector = [0.1, 0.2, 0.3]
            mock_embedding.return_value = mock_vector
            service_test.dao.find_by_embedding.return_value = []

            result = service_test.semantic_search_description("fail query")

            assert result == []

        @patch('src.service.search_engine.u.embedding')
        def test_semantic_search_embedding_error(self, mock_embedding, service_test):
            mock_embedding.side_effect = Exception("Embedding Error")

            result = service_test.semantic_search_description("test query")

            assert result == []

        @patch('src.service.search_engine.u.embedding')
        def test_semantic_search_dao_error(self, mock_embedding, service_test):
            mock_vector = [0.1, 0.2, 0.3]
            mock_embedding.return_value = mock_vector
            service_test.dao.find_by_embedding.side_effect = Exception("DB Error")

            result = service_test.semantic_search_description("test query")

            assert result == []

    class TestRandom:
        @patch('src.service.search_engine.randint')
        def test_random_ok(self, mock_randint, service_test):
            service_test.dao.get_max_id.return_value = 100
            mock_randint.return_value = 42

            card = Card(id_card=42, card_name="CardRandom")
            service_test.dao.get_by_parameter.return_value = [card]

            result = service_test.random()

            assert result == card
            service_test.dao.get_by_parameter.assert_called_once_with("id_card", 42)

        @patch('src.service.search_engine.randint')
        def test_random_none_result(self, mock_randint, service_test):
            service_test.dao.get_max_id.return_value = 100
            mock_randint.return_value = 50
            service_test.dao.get_by_parameter.return_value = None

            result = service_test.random()

            assert result is None

        @patch('src.service.search_engine.randint')
        def test_random_dao_error(self, mock_randint, service_test):
            service_test.dao.get_max_id.return_value = 100
            mock_randint.return_value = 50
            service_test.dao.get_by_parameter.side_effect = Exception("DB Error")

            result = service_test.random()

            assert result is None
