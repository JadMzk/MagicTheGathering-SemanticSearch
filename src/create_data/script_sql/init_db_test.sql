DROP SCHEMA IF EXISTS mtg_test CASCADE;
CREATE SCHEMA mtg_test;

SET search_path TO mtg_test;

-- USERS
CREATE TABLE IF NOT EXISTS users (
    id_user SERIAL PRIMARY KEY,
    hashed_password TEXT NOT NULL,
    user_name TEXT NOT NULL UNIQUE,
    role TEXT NOT NULL
);

-- CARDS
CREATE TABLE IF NOT EXISTS cards (
    id_card SERIAL PRIMARY KEY,
    id_card_magic TEXT,
    card_name TEXT NOT NULL,
    mana_cost TEXT,
    mana_value INTEGER,
    text TEXT,
    power TEXT,
    toughness TEXT
);

-- FAVORITES
CREATE TABLE IF NOT EXISTS favorites (
    id_user INTEGER REFERENCES users(id_user) ON DELETE CASCADE,
    id_card INTEGER REFERENCES cards(id_card) ON DELETE CASCADE,
    PRIMARY KEY (id_user, id_card)
);

-- DECK FORMATS
CREATE TABLE IF NOT EXISTS decks_formats (
    id_format SERIAL PRIMARY KEY,
    format_name TEXT UNIQUE,
    min_size INTEGER,
    max_size INTEGER,
    max_copies INTEGER
);

-- DECKS
CREATE TABLE IF NOT EXISTS decks (
    id_deck SERIAL PRIMARY KEY,
    id_user INTEGER REFERENCES users(id_user) ON DELETE CASCADE,
    deck_name TEXT,
    id_format INTEGER REFERENCES decks_formats(id_format) ON DELETE SET NULL
);

-- DECK CARDS
CREATE TABLE IF NOT EXISTS deck_cards (
    id_deck INTEGER REFERENCES decks(id_deck) ON DELETE CASCADE,
    id_card INTEGER REFERENCES cards(id_card) ON DELETE CASCADE,
    quantity INTEGER NOT NULL,
    PRIMARY KEY (id_deck, id_card)
);

-- FORMAT BANNED CARDS
CREATE TABLE IF NOT EXISTS format_banned_cards (
    id_format INTEGER REFERENCES decks_formats(id_format) ON DELETE CASCADE,
    id_card INTEGER REFERENCES cards(id_card) ON DELETE CASCADE,
    PRIMARY KEY (id_format, id_card)
);

-- EMBEDDINGS
CREATE TABLE IF NOT EXISTS card_embeddings (
    card_name TEXT,
    embedding_type TEXT,
    vector TEXT,
    PRIMARY KEY (card_name, embedding_type)
);

-- SUBTYPES / SUPERTYPES / TYPES
CREATE TABLE IF NOT EXISTS subtypes (
    id_subtype SERIAL PRIMARY KEY,
    subtype_name TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS supertypes (
    id_supertype SERIAL PRIMARY KEY,
    supertype_name TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS types (
    id_type SERIAL PRIMARY KEY,
    type_name TEXT UNIQUE
);

-- LINK TABLES (Many-to-Many)
CREATE TABLE IF NOT EXISTS card_subtypes (
    id_card_magic TEXT,
    id_subtype INTEGER REFERENCES subtypes(id_subtype),
    PRIMARY KEY (id_card_magic, id_subtype)
);

CREATE TABLE IF NOT EXISTS card_supertypes (
    id_card_magic TEXT,
    id_supertype INTEGER REFERENCES supertypes(id_supertype),
    PRIMARY KEY (id_card_magic, id_supertype)
);

CREATE TABLE IF NOT EXISTS card_types (
    id_card_magic TEXT,
    id_type INTEGER REFERENCES types(id_type),
    PRIMARY KEY (id_card_magic, id_type)
);

-- CARD IMAGES
CREATE TABLE IF NOT EXISTS card_images (
    id_card_magic TEXT PRIMARY KEY,
    url_image TEXT
);
