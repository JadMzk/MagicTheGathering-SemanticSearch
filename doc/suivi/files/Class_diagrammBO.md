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

  +repr(): string
  +str(): string
}

class Collection {
  <<abstract>>
  +repr(): string
  +str(): string
}

class Favorite {
  +repr(): string
  +str(): string
}

class Deck {
  +id_deck: int
  +name: string
  +format: Format

  +repr(): string
  +str(): string
}

class Format {
  +id_format: int
  +format_name: string
  +min_size: int
  +max_size: int
  +max_copies: int

  +repr(): string
  +str(): string
}

class User {
  <<abstract>>
  +id_user: int
  +repr(): string
  +str(): string
}

class RegisteredUser {
  +id_user: int
  +username: string
  +hashed_password: string
  +role: string

  +repr(): string
  +str(): string
}

class Guest {
  +repr(): string
  +str(): string
}

class Player {
  +repr(): string
  +str(): string
}

class Admin {
  +repr(): string
  +str(): string
}

%% =======================
%% RELATIONSHIPS
%% =======================

Collection "1" o-- "0.." Card : contains
Collection <|-- Deck
Collection <|-- Favorite

Deck "1" o-- "0.." Card : contains
Favorite "1" o-- "0.." Card : contains

User <|-- Guest
User <|-- RegisteredUser
RegisteredUser <|-- Player
Player <|-- Admin

Player "1" o-- "0.." Deck : owns
Player "1" o-- "1" Favorite : favorites

Deck "1" --> "1" Format : follows
Format "1" o-- "0..*" Deck : applies to
