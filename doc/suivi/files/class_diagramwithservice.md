```mermaid
classDiagram
%% =======================
%% BUSINESS OBJECTS
%% =======================
class Card {
  -_card_name: string
  -_mana_cost: string
  -_mana_value: int
  -_types: string[]
  -_supertypes: string[]
  -_subtypes: string[]
  -_text: string
  -_power: string
  -_toughness: string
  -_id_card: int
  -_id_card_magic: str 
  +__repr__(): string
  +__str__(): string
  +__eq__(): bool
  +__hash__(): int
}

class Collection {
    <<abstract>>
  +cards: Card[]
  +add_card(card: Card): void
  +remove_card(card: Card): void
  +list_cards(): Card[]
  +__repr__(): string
  +__str__(): string
}

class Favorite {
  +add_card(card: Card): void
  +remove_card(card: Card): void
  +list_cards(): Card[]
  +__repr__(): string
  +__str__(): string
}

class Deck {
  +id_deck: int
  +name: string
  +format: Format
  +randomize(pool: Card[], format: string): Deck
  +validate(pool:Card[]): bool
  +__repr__(): string
  +__str__(): string
}

class Format {
  +id_format: int
  +format_name: string
  +min_size: int
  +max_size: int
  +max_copies: int
  +banned_cards: Card[]
  +__repr__(): string
  +__str__(): string
}

class SearchEngine {
  +search_scope: string <<all|favorites|deck>>
  +semantic_search_general(query: string, topK: int): Card[]
  +semantic_search_description(query: string, topK: int): Card[]
  +filter_by(filters: dict): Card[]
  +search_by_name(name: string, exact: bool): Card[]
  +search_by_id(id_card: string): Card
  +random_cards(n: int = 1): Card[]
}

class User {
  <<abstract>>
  +id_user: int
  +get_role(): string
  +__repr__(): string
  +__str__(): string
}

class RegisteredUser {
  +id_user: int
  +username: string
  +hashed_password: string
  +__repr__(): string
  +__str__(): string
}

class Guest {
  +__repr__(): string
  +__str__(): string
}

class Player {
  +createDeck(name, format): Deck
  +saveDeck(deck: Deck): void
  +listDecks(): Deck[]
  +showDeck(deckId: int): str[]
  +addFavorite(card: Card): void
  +removeFavorite(card: Card): void
  +listFavorites(): str[]
  +showFavorite(collection: Collection): str[]
  +__repr__(): string
  +__str__(): string
}

class Admin {
  +addCard(card: Card): void
  +removeCard(cardId: int): void
  +addFormat(name: string, rules: dict): void
  +consult_logs(): string
  +__repr__(): string
  +__str__(): string
}

class Log {
  +id_log: int
  +timestamp: datetime
  +id_user: int
  +role: string
  +action: string
  +message: string
  +level: string
  +context: string
  +__repr__(): string
  +__str__(): string
}

%% =======================
%% SERVICE CLASSES
%% =======================
class RegisteredUserService {
  -dao
  +__init__(dao)
  +register_user(username: string, password: string): RegisteredUser
  +authenticate_user(username: string, password: string): Optional[RegisteredUser]
  +get_user_by_id(id_user: int): Optional[RegisteredUser]
  +__repr__(): string
  +__str__(): string
}

class UserService {
  -registered_user_service: RegisteredUserService
  -sessions: dict[str, int]
  +__init__(registered_user_service: RegisteredUserService)
  +register(username: string, password: string): RegisteredUser
  +login(username: string, password: string): Optional[str]
  +logout(session_id: str): void
  +get_user_by_session(session_id: str): Optional[RegisteredUser]
  +__repr__(): string
  +__str__(): string
}

class CollectionService {
  <<abstract>>
  +add_card(card: Card)
  +remove_card(card: Card)
  +list_cards(): List[Card]
}

class FavoriteService {
  -dao
  +__init__(favorite_dao)
  +add_card(card: Card)
  +remove_card(card: Card)
  +list_cards(): List[Card]
}

class DeckService {
  -dao
  -format: FormatService
  +__init__()
  +create_deck()
  +delete_deck()
  +validate_deck()
}

class LogService {
  -dao
  +__init__()
  +create_log(message: str, level: str): void
  +get_logs(): List[Log]
  +delete_log(id_log: int): void
}

class PlayerService {
  -player: Player
  -deck_service: DeckService
  -favorite_service: FavoriteService
  -log_service: LogService
  +__init__(player: Player, deck_service: DeckService, favorite_service: FavoriteService, log_service: LogService)
  +create_deck(name: str, format: Format): Deck
  +add_favorite(card: Card): void
  +remove_favorite(card: Card): void
  +list_decks(): Deck[]
  +list_favorites(): Card[]
  +__repr__(): string
  +__str__(): string
}

class AdminService {
  +__init__(player_service: PlayerService, log_service: LogService, registered_user_service: RegisteredUserService)
  +add_card(card: Card): void
  +remove_card(card_id: int): void
  +add_format(name: string, rules: dict): void
  +consult_logs(): str
  +__repr__(): string
  +__str__(): string
}

%% =======================
%% RELATIONSHIPS
%% =======================
Collection "1" o-- "0..*" Card : contains
Collection <|-- Deck
Collection <|-- Favorite

Deck "1" o-- "0..*" Card : contains
Favorite "1" o-- "0..*" Card : contains

User <|-- Guest
User <|-- RegisteredUser
RegisteredUser <|-- Player
Player <|-- Admin

Player "1" o-- "0..*" Deck : owns
Player "1" o-- "1" Favorite : favorites
Deck "1" --> "1" Format : follows
Format "1" o-- "0..*" Deck : applies to

SearchEngine ..> Card : returns
Log "0..*" --> "1" User : belongs to

RegisteredUserService --> RegisteredUser : manipulates
UserService --> RegisteredUserService : uses
UserService --> RegisteredUser : manages sessions for

CollectionService --> Card : manages
FavoriteService --|> CollectionService
DeckService --|> CollectionService

PlayerService --> Player : manages
PlayerService --> DeckService : uses
PlayerService --> FavoriteService : uses
PlayerService --> LogService : logs actions
AdminService --|> PlayerService
AdminService --> LogService : uses
AdminService --> RegisteredUserService : uses
AdminService --> Card : manipulates
LogService --> Log : manages

