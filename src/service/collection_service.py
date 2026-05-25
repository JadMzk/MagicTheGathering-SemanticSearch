from abc import ABC, abstractmethod
from typing import List
from src.business_object.card import Card


class CollectionService(ABC):
    """Abstract base class for services managing collections of Cards."""

    @abstractmethod
    def add_card(self, id_user: int, item: Card):
        pass

    @abstractmethod
    def remove_card(self, id_user: int, item: Card):
        pass

    @abstractmethod
    def list_items(self, id_user: int) -> List[Card]:
        pass
