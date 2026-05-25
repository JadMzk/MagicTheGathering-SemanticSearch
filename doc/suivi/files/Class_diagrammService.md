```mermaid
classDiagram

%% =======================
%% SERVICE CLASSES
%% =======================

class RegisteredUserService {
  -dao
  +__init__(dao)
  +register_user(username: string, password: string): RegisteredUser
  +authenticate_user(username: string, password: string): Optional[RegisteredUser]
  +get_user_by_id(id_user: int): Optional[RegisteredUser]
}

class UserService {
  -registered_user_service: RegisteredUserService
  -sessions: dict[str, int]
  +__init__(registered_user_service: RegisteredUserService)
  +register(username: string, password: string): RegisteredUser
  +login(username: string, password: string): Optional[str]
  +logout(session_id: str): void
  +get_user_by_session(session_id: str): Optional[RegisteredUser]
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
  -format_service: FormatService
  +__init__(dao, format_service)
  +create_deck(user_id: int, name: string, format: Format): Deck
  +delete_deck(deck_id: int)
  +validate_deck(deck: Deck): bool
  +list_decks(user_id: int): List[Deck]
}

class SearchEngine {
  +semantic_search_general(query: string, topK: int): Card[]
  +semantic_search_description(query: string, topK: int): Card[]
  +filter_by(filters: dict): Card[]
  +search_by_name(name: string, exact: bool): Card[]
  +search_by_id(id_card: string): Card
  +random_cards(n: int = 1): Card[]
}

class AdminService {
  -registered_user_service: RegisteredUserService
  -deck_service: DeckService
  -favorite_service: FavoriteService
  +__init__(registered_user_service, deck_service, favorite_service)
  +add_card(card: Card): void
  +remove_card(card_id: int): void
  +add_format(name: string, rules: dict): void
  +consult_logs(): str
}

%% =======================
%% RELATIONS
%% =======================

UserService --> RegisteredUserService : uses
FavoriteService --|> CollectionService
DeckService --|> CollectionService

AdminService --> RegisteredUserService
AdminService --> DeckService
AdminService --> FavoriteService
