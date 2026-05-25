```mermaid
sequenceDiagram
    participant User
    participant Service as DeckService
    participant CardDAO as card_dao
    participant FormatDAO as format_dao
    participant DAO as dao<br/>(DB access)

    User->>Service: submit_new_deck(id_format, id_user, deck_name, card_ids)

    Service->>Service: Check card_ids not empty

    loop For each distinct card_id
        Service->>CardDAO: get_by_parameter("id_card", card_id)
        CardDAO-->>Service: Return Card BO list
        Service->>Service: Add card(s) to cards_list
    end

    Service->>Service: Create Deck BO (deck_bo)

    Service->>Service: insert_deck(deck_bo)

    %% Inside insert_deck
    Service->>FormatDAO: get_format_by_id(deck.id_format)
    FormatDAO-->>Service: Return Format BO

    Service->>Service: validate_deck(deck)

    %% Inside validate_deck
    Service->>FormatDAO: get_format_by_id(deck.id_format)
    FormatDAO-->>Service: Return Format BO
    Service->>Service: Check deck size and card restrictions

    %% Back to insert_deck
    Service->>DAO: insert_deck(deck)
    DAO-->>Service: Return new deck_id

    Service->>Service: Assign id_deck to deck

    Service-->>User: Return created Deck BO
