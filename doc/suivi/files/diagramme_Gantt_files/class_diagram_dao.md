classDiagram
class CardDAO {
  +get_by_id(cardId: int): Card
  +get_by_name_exact(name: string): Card
  +get_by_name(name: string): Card[]
  +get_by_mana_cost(mana_cost: string): Card[]
  +get_by_mana_value(min: float, max: float): Card[]
  +get_by_type_line(type_line: string): Card[]
  +get_by_keywords(keywords: string[]): Card[]
  +get_by_text(text: string): Card[]
  +get_by_supertypes(supertype: string): Card[]
  +get_by_subtypes(subtype: string): Card[]
  +get_by_power(power: string): Card[]
  +get_by_toughness(toughness: string): Card[]
  +insert_card(card: Card): void
  +delete_card(id: int): void
  +get_embedding_text(cardId: int): float[]
  +get_embedding_general(cardId: int): float[]
  +get_all_cards(): Card[]
  +update_card(card: Card): void
  +find_by_embedding(vector: list[float], nb_neighbours: int = 5) -> Card[]
  +get_max_id(): int
}


class DeckDAO {
  +insert_deck(userId: int, name: string, format: string): Deck
  +add_card_to_deck(deckId: int, cardId: int, qty: int): void
  +remove_card_from_deck(deckId: int, cardId: int, qty: int): void
  +get_deck_by_id(deckId: int): Deck
  +get_deck_by_user(userId: int): Deck[]
  +delete_deck(deckId: int): void
  +update_deck(deck: Deck): void
  +count_decks_by_user(userId: int): int
}

class UserDAO {
  +get_role(userId: int): string
  +insert_user(userId: int, username: string, role: string, password: string): RegisteredUser
  +delete_user(userId: int): void
  +get_registereduser_by_id(userId: int): RegisteredUser
  +update_password(userId: int, newPassword: string): void
  +list_users(): RegisteredUser[]
  +count_decks_by_user(userId: int): int
}

class FormatDAO {
  +get_all_formats(): Format[]
  +get_format_by_name(name: string): Format
  +insert_format(format: Format): void
  +delete_format(name: string): void
  +update_format(format: Format): void
}

class FavoriteDAO {
  +add_favorite(userId: int, cardId: int): void
  +remove_favorite(userId: int, cardId: int): void
  +get_favorites_by_user(userId: int): Card[]
}
 class LogDAO {
  +insert_log(log: Log): void
  +get_logs_by_user(userId: int): Log[]
  +get_logs_by_level(level: string): Log[]
  +get_recent_logs(limit: int): Log[]
  +get_all_logs(): Log[]
  +delete_log(logId: int): void
}

CardDAO --> Card
DeckDAO --> Deck
UserDAO --> RegisteredUser
FormatDAO --> Format
FavoriteDAO --> Card
FavoriteDAO --> Player
