```mermaid
flowchart TD
    %% Start/End
    Start([Start]) --> Login[User logs in]

    %% User selects a card
    Login --> SelectCard[User selects a Card from DB]

    %% Confirm favorite
    SelectCard --> ConfirmFavorite{Add to Favorites?}

    ConfirmFavorite -- No --> SelectCard
    ConfirmFavorite -- Yes --> SaveFavorite[Save Card in FavoriteCard table]

    SaveFavorite --> End([End])