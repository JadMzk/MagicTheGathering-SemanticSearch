```mermaid
flowchart TD
    %% Start/End
    Start([Start]) --> Login[User logs in]

    %% User selects format
    Login --> SelectFormat[User selects a Format]
    SelectFormat --> CheckFormat{Is Format valid?}
    CheckFormat -- No --> ErrorFormat[Show error: invalid Format] --> SelectFormat
    CheckFormat -- Yes --> CreateDeck[User creates a new Deck]

    %% Add cards
    CreateDeck --> AddCards[User adds Cards from DB]
    AddCards --> CheckRules{Deck respects Format rules?}

    CheckRules -- No --> ErrorDeck[Show error: deck invalid] --> AddCards
    CheckRules -- Yes --> SaveDeck[Save Deck in DB]

    SaveDeck --> End([End])
