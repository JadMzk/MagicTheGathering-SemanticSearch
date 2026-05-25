import pytest
from dotenv import load_dotenv

from src.dao.card_dao import CardDAO
from src.business_object.card import Card
from src.dao.db_connection import DBConnection
from src.dao.deck_dao import DeckDAO
from src.dao.favorite_dao import FavoriteDAO
from src.dao.format_dao import FormatDAO
from src.business_object.format import Format
from src.dao.registered_user_dao import RegisteredUserDAO


load_dotenv()


@pytest.fixture(scope="session")
def db_connector_test():
    return DBConnection(Test=True)


@pytest.fixture(scope="function")
def clean_database(db_connector_test):
    tables = [
        "card_embeddings", "card_subtypes", "card_supertypes", "card_types", "cards", "deck_cards",
        "decks", "decks_formats", "favorites", "format_banned_cards", "users"
    ]
    for table in tables:
        with db_connector_test.connection as connection:
            with connection.cursor() as cursor:
                try:
                    cursor.execute(f"TRUNCATE TABLE {db_connector_test.schema}.{table} "
                                   "RESTART IDENTITY CASCADE")
                except Exception as e:
                    print(f"Erreur lors du nettoyage de {table}: {e}")
                    raise
    yield db_connector_test


@pytest.fixture
def card_dao(db_connector_test):
    return CardDAO(db_connector_test)


@pytest.fixture
def deck_dao(db_connector_test):
    return DeckDAO(db_connector_test)


@pytest.fixture
def favorite_dao(db_connector_test):
    return FavoriteDAO(db_connector_test)


@pytest.fixture
def format_dao(db_connector_test):
    return FormatDAO(db_connector_test)


@pytest.fixture
def registered_user_dao(db_connector_test):
    return RegisteredUserDAO(db_connector_test)


@pytest.fixture
def sample_registered_user(registered_user_dao, clean_database):
    registered_user = registered_user_dao.insert_user(
        username="ludo2ne",
        role="player",
        hashed_password="khiophzakj"
    )
    return registered_user


@pytest.fixture
def sample_registered_user_role(registered_user_dao, clean_database):
    registered_user = registered_user_dao.insert_user(
        username="ludo2ne_test",
        role="farfadet",
        hashed_password="ThisProjectIsTheBestIHaveEverSeen"
    )
    return registered_user


@pytest.fixture
def sample_card():
    return Card(
        id_card=1,
        id_card_magic="abcd12345",  # identifiant externe (par ex. Scryfall ou MTGJSON)
        card_name="Test Card",
        mana_cost="{1}{G}",        # exemple : 1 mana incolore + 1 vert
        mana_value=2,
        types=["Creature"],        # liste de types (ex: ["Creature", "Elf"])
        supertypes=["Legendary"],  # ex: ["Basic", "Legendary"]
        subtypes=["Elf", "Warrior"],
        text="When Test Card enters the battlefield, draw a card.",
        power="2",
        toughness="2"
    )


@pytest.fixture
def sample_card_girl():
    return Card(
        id_card=4,
        id_card_magic="abcd1234",  # identifiant externe (par ex. Scryfall ou MTGJSON)
        card_name="A Girl and Her Dogs",
        mana_cost="{1}{G}",        # exemple : 1 mana incolore + 1 vert
        mana_value=2,
        types=["Creature"],        # liste de types (ex: ["Creature", "Elf"])
        supertypes=["Legendary"],  # ex: ["Basic", "Legendary"]
        subtypes=["Elf", "Warrior"],
        text="When Test Card enters the battlefield, draw a card.",
        power="2",
        toughness="2"
    )


@pytest.fixture
def sample_card_in_db(card_dao, sample_card, db_connector_test, clean_database):
    """Insère une carte de test en base avec ses types"""
    # Pré-insère les types nécessaires
    with db_connector_test.connection as connection:
        with connection.cursor() as cursor:
            # Insert types
            for type_name in sample_card.types:
                cursor.execute(
                    """
                    INSERT INTO types (type_name)
                    VALUES (%(type_name)s)
                    ON CONFLICT DO NOTHING
                    RETURNING id_type;
                    """,
                    {"type_name": type_name}
                )
            # Insert supertypes
            for supertype in sample_card.supertypes:
                cursor.execute(
                    """
                    INSERT INTO supertypes (supertype_name)
                    VALUES (%(supertype_name)s)
                    ON CONFLICT DO NOTHING
                    RETURNING id_supertype;
                    """,
                    {"supertype_name": supertype}
                )
            # Insert subtypes
            for subtype in sample_card.subtypes:
                cursor.execute(
                    """
                    INSERT INTO subtypes (subtype_name)
                    VALUES (%(subtype_name)s)
                    ON CONFLICT DO NOTHING
                    RETURNING id_subtype;
                    """,
                    {"subtype_name": subtype}
                )
        connection.commit()

    card_dao.insert_card(sample_card)
    return sample_card


@pytest.fixture
def sample_card2():
    """Deuxième carte pour les tests"""
    return Card(
        id_card=None,
        id_card_magic="efgh5678",
        card_name="Second Test Card",
        mana_cost="{2}{U}",
        mana_value=3,
        types=["Instant"],
        supertypes=[],
        subtypes=[],
        text="Counter target spell.",
        power="1",
        toughness="1"
    )


@pytest.fixture
def sample_card2_in_db(card_dao, sample_card2, db_connector_test, clean_database):
    """Insère la deuxième carte en base"""
    # Pré-insère les types nécessaires
    with db_connector_test.connection as connection:
        with connection.cursor() as cursor:
            for type_name in sample_card2.types:
                cursor.execute(
                    """
                    INSERT INTO types (type_name)
                    VALUES (%(type_name)s)
                    ON CONFLICT DO NOTHING;
                    """,
                    {"type_name": type_name}
                )
        connection.commit()

    card_dao.insert_card(sample_card2)
    return sample_card2


@pytest.fixture
def sample_card3():
    """Troisième carte pour les tests"""
    return Card(
        id_card=None,
        id_card_magic="ijkl9012",
        card_name="Third Test Card",
        mana_cost="{3}{R}{R}",
        mana_value=5,
        types=["Sorcery"],
        supertypes=[],
        subtypes=["Arcane"],
        text="Deal 5 damage to any target.",
        power="1",
        toughness="1"
    )


@pytest.fixture
def sample_card3_in_db(insert_card_with_types, sample_card3):
    """Troisième carte insérée en base"""
    id_card3 = insert_card_with_types(sample_card3)
    sample_card3 = Card(id_card=id_card3,
                        id_card_magic="ijkl9012",
                        card_name="Third Test Card",
                        mana_cost="{3}{R}{R}",
                        mana_value=5,
                        types=["Sorcery"],
                        supertypes=[],
                        subtypes=["Arcane"],
                        text="Deal 5 damage to any target.",
                        power="1",
                        toughness="1")
    return sample_card3


@pytest.fixture(scope="function")
def sample_card_4():
    """
    Fixture to provide a sample Card object for testing.
    """
    return Card(
        id_card=None,
        id_card_magic="test-magic-id-001",
        card_name="Test Lightning Bolt",
        mana_cost="{R}",
        mana_value=1,
        types=["Instant"],
        supertypes=[],
        subtypes=[],
        text="Test Lightning Bolt deals 3 damage to any target.",
        power="",
        toughness=""
    )


@pytest.fixture(scope="function")
def sample_creature_card():
    """
    Fixture to provide a sample Creature card for testing.
    """
    return Card(
        id_card=None,
        id_card_magic="test-magic-id-002",
        card_name="Test Grizzly Bears",
        mana_cost="{1}{G}",
        mana_value=2,
        types=["Creature"],
        supertypes=[],
        subtypes=["Bear"],
        text="",
        power="2",
        toughness="2"
    )


@pytest.fixture
def sample_format_minimal():
    """Format sans cartes bannies"""
    return Format(
        id_format=None,  # will be generated by the DB
        format_name="Standard",
        min_size=60,
        max_size=100,
        max_copies=4,
        banned_cards=[]
    )


@pytest.fixture
def sample_format_with_banned(sample_card):
    """Format avec une carte bannie"""
    return Format(
        id_format=None,
        format_name="Modern",
        min_size=60,
        max_size=100,
        max_copies=4,
        banned_cards=[sample_card]
    )


@pytest.fixture
def insert_card_with_types(card_dao, db_connector_test):
    """Helper pour insérer une carte complète avec types/supertypes/subtypes"""
    def _insert(card: Card):
        with db_connector_test.connection as connection:
            with connection.cursor() as cursor:
                # Insert card
                cursor.execute(
                    """
                    INSERT INTO cards (id_card_magic, card_name, mana_cost,
                                     mana_value, text, power, toughness)
                    VALUES (%(id_card_magic)s, %(card_name)s, %(mana_cost)s,
                           %(mana_value)s, %(text)s, %(power)s, %(toughness)s)
                    RETURNING id_card;
                    """,
                    {
                        "id_card_magic": card.id_card_magic,
                        "card_name": card.card_name,
                        "mana_cost": card.mana_cost,
                        "mana_value": card.mana_value,
                        "text": card.text,
                        "power": card.power,
                        "toughness": card.toughness
                    }
                )
                id_card = cursor.fetchone()["id_card"]

                # Insert types
                for type_name in card.types:
                    cursor.execute(
                        """
                        SELECT id_type
                        FROM types
                        WHERE type_name = %(type_name)s;
                        """,
                        {"type_name": type_name}
                    )
                    id_type_dict = cursor.fetchone()
                    cursor.execute(
                        """
                        INSERT INTO card_types (id_card_magic, id_type)
                        VALUES (%(id_card_magic)s, %(id_type)s);
                        """,
                        {"id_card_magic": card.id_card_magic,
                         "id_type": id_type_dict["id_type"]}
                    )
                # Insert supertypes
                for supertype_name in card.supertypes:
                    cursor.execute(
                        """
                        SELECT id_supertype
                        FROM supertypes
                        WHERE supertype_name = %(supertype_name)s;
                        """,
                        {"supertype_name": supertype_name}
                    )
                    id_supertype_dict = cursor.fetchone()
                    cursor.execute(
                        """
                        INSERT INTO card_supertypes (id_card_magic, id_supertype)
                        VALUES (%(id_card_magic)s, %(id_supertype)s);
                        """,
                        {"id_card_magic": card.id_card_magic,
                         "id_supertype": id_supertype_dict["id_supertype"]}
                    )

                # Insert subtypes
                for subtype_name in card.subtypes:
                    cursor.execute(
                        """
                        SELECT id_subtype
                        FROM subtypes
                        WHERE subtype_name = %(subtype_name)s;
                        """,
                        {"subtype_name": subtype_name}
                    )
                    id_subtype_dict = cursor.fetchone()
                    cursor.execute(
                        """
                        INSERT INTO card_subtypes (id_card_magic, id_subtype)
                        VALUES (%(id_card_magic)s, %(id_subtype)s);
                        """,
                        {"id_card_magic": card.id_card_magic,
                         "id_subtype": id_subtype_dict["id_subtype"]}
                    )
        return id_card
    return _insert


@pytest.fixture
def sample_format_in_db(format_dao, clean_database):
    """Deuxième format pour les tests de mise à jour"""
    from src.business_object.format import Format
    format_obj = Format(
        id_format=None,
        format_name="Commander",
        min_size=100,
        max_size=100,
        max_copies=1,
        banned_cards=[]
    )
    id_format = format_dao.insert_format(format_obj)
    # create new format with the id
    return Format(
        id_format=id_format,
        format_name="Commander",
        min_size=100,
        max_size=100,
        max_copies=1,
        banned_cards=[]
    )


@pytest.fixture
def sample_deck(sample_registered_user, sample_card_in_db, sample_format_in_db):
    """Deck de base pour les tests"""
    from src.business_object.deck import Deck
    return Deck(
        id_deck=None,
        id_user=sample_registered_user.id_user,
        deck_name="Test Deck",
        id_format=sample_format_in_db.id_format,
        cards=[sample_card_in_db, sample_card_in_db]
    )


@pytest.fixture
def sample_deck_with_multiple_cards(sample_registered_user, sample_card_in_db,
                                    sample_card2_in_db, sample_card3_in_db,
                                    sample_format_in_db):
    """Deck avec plusieurs cartes différentes"""
    from src.business_object.deck import Deck
    return Deck(
        id_deck=None,
        id_user=sample_registered_user.id_user,
        deck_name="Multi-Card Deck",
        id_format=sample_format_in_db.id_format,
        cards=[sample_card_in_db, sample_card2_in_db, sample_card3_in_db, sample_card_in_db]
    )


@pytest.fixture
def sample_deck_with_duplicates(sample_registered_user, sample_card_in_db, sample_format_in_db):
    """Deck avec plusieurs exemplaires de la même carte"""
    from src.business_object.deck import Deck
    return Deck(
        id_deck=None,
        id_user=sample_registered_user.id_user,
        deck_name="Duplicate Deck",
        id_format=sample_format_in_db.id_format,
        cards=[sample_card_in_db] * 4
    )


@pytest.fixture
def sample_deck_empty(sample_registered_user, sample_format_in_db):
    """Deck vide (sans cartes)"""
    from src.business_object.deck import Deck
    return Deck(
        id_deck=None,
        id_user=sample_registered_user.id_user,
        deck_name="Empty Deck",
        id_format=sample_format_in_db.id_format,
        cards=[]
    )


@pytest.fixture
def sample_deck_in_db(deck_dao, sample_deck, clean_database):
    """Deck inséré en base de données"""
    from src.business_object.deck import Deck
    id_deck = deck_dao.insert_deck(sample_deck)
    # Créer un nouveau Deck avec l'ID
    return Deck(
        id_deck=id_deck,
        id_user=sample_deck.id_user,
        deck_name=sample_deck.deck_name,
        id_format=sample_deck.id_format,
        cards=sample_deck.cards
    )


@pytest.fixture
def sample_deck_with_duplicates_in_db(deck_dao, sample_deck_with_duplicates, clean_database):
    """Deck avec duplicates inséré en base"""
    from src.business_object.deck import Deck
    id_deck = deck_dao.insert_deck(sample_deck_with_duplicates)
    # Créer un nouveau Deck avec l'ID
    return Deck(
        id_deck=id_deck,
        id_user=sample_deck_with_duplicates.id_user,
        deck_name=sample_deck_with_duplicates.deck_name,
        id_format=sample_deck_with_duplicates.id_format,
        cards=sample_deck_with_duplicates.cards
    )


@pytest.fixture
def multiple_decks_same_user_in_db(deck_dao, sample_registered_user, sample_card_in_db,
                                   sample_format_in_db, clean_database):
    """Plusieurs decks pour le même utilisateur"""
    from src.business_object.deck import Deck
    decks = []
    for i in range(3):
        deck = Deck(
            id_deck=None,
            id_user=sample_registered_user.id_user,
            deck_name=f"Deck {i}",
            id_format=sample_format_in_db.id_format,
            cards=[sample_card_in_db] * (i + 1)
        )
        id_deck = deck_dao.insert_deck(deck)
        # Créer un nouveau Deck avec l'ID
        deck_with_id = Deck(
            id_deck=id_deck,
            id_user=sample_registered_user.id_user,
            deck_name=f"Deck {i}",
            id_format=sample_format_in_db.id_format,
            cards=[sample_card_in_db] * (i + 1)
        )
        decks.append(deck_with_id)
    return decks


@pytest.fixture
def multiple_users_with_decks_in_db(deck_dao, registered_user_dao, sample_card_in_db,
                                    sample_format_in_db, clean_database):
    """Plusieurs utilisateurs avec leurs propres decks"""
    from src.business_object.deck import Deck
    users_decks = {}
    for i in range(2):
        user = registered_user_dao.insert_user(
            username=f"user_deck_{i}",
            role="player",
            hashed_password=f"hash_deck_{i}"
        )
        user_decks = []
        for j in range(2):
            deck = Deck(
                id_deck=None,
                id_user=user.id_user,
                deck_name=f"User{i}_Deck{j}",
                id_format=sample_format_in_db.id_format,
                cards=[sample_card_in_db]
            )
            id_deck = deck_dao.insert_deck(deck)
            # Créer un nouveau Deck avec l'ID
            deck_with_id = Deck(
                id_deck=id_deck,
                id_user=user.id_user,
                deck_name=f"User{i}_Deck{j}",
                id_format=sample_format_in_db.id_format,
                cards=[sample_card_in_db]
            )
            user_decks.append(deck_with_id)
        users_decks[user.id_user] = user_decks
    return users_decks
