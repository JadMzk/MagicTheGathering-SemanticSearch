```mermaid
sequenceDiagram
    participant User
    participant Service as SearchEngine
    participant Emb as Embedding (u.embedding)
    participant DAO as CardDAO
    participant DB as Database

    User->>Service: semantic_search_description(query)

    Service->>Emb: embedding(query)
    Emb-->>Service: Return vector

    Service->>DAO: find_by_embedding(vector)

    DAO->>DB: Query nearest embedding matches
    DB-->>DAO: Return rows

    loop For each card
        DAO->>DB: _build_card_from_row(row)
        DB-->>DAO: Return Card

        DAO->>DB: get_url(id_magic_card)
        DB-->>DAO: url_image or None
    end

    DAO-->>Service: List[Card]

    Service-->>User: Final list of Cards with metadata
