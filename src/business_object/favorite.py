from src.business_object.collection import Collection


class Favorite(Collection):
    """
    Represents a collection of cards marked as favorites by a user.

    This class is a specialized `Collection` that groups all `Card`
    objects a player has chosen as favorites for quick access or display.

    Parameters
    ----------
    cards : list[Card]
        The list of Card objects contained in the collection favorite.
    """

    def __init__(self, cards):
        super().__init__(cards)

    def __repr__(self) -> str:
        if not self.cards:
            return "<Favorite cards: no cards>"
        names = ", ".join(card.card_name for card in self.cards)
        return f"<Favorite cards: {names}>"

    def __str__(self) -> str:
        if not self.cards:
            return "The player didn't save favorites cards"
        elif len(self.cards) == 1:
            return f"The favorite card saved by the player is: {self.cards[0].card_name}"
        else:
            card_names = ", ".join(card.card_name for card in self.cards)
            return f"The favorite cards saved by the player are: {card_names}"
