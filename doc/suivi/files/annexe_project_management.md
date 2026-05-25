“The development will be carried out collectively and in a waterfall approach. The phases of preliminary study, high-level design, implementation, and validation follow one another over time.”

1 Preliminary Study


"This first analysis phase consists of formalizing the needs described in the specifications (the subject, the point of view of the client or project owner). It should make it possible to establish:The scope of the target information system by clarifying aspects of the subject that may appear unclear."

Magic: The Gathering is a trading card game. It has more than 50,000 playable cards. There are many card types, such as creatures, lands, artifact cards, planeswalker cards, and enchantments, etc., that have special use cases. On each creature card—which makes up a large part of the 50,000 cards—there is a name, an illustration, a card type, a short rules description and lore, and two numbers representing the creature’s power and toughness. [ONLY A SEMANTIC SEARCH ON CREATURE CARDS?] The inputs the user provides for the semantic search need to be based on the description part of the cards, which describes the actions and the behavior of the character. So this type of search will only be available for creatures. Another idea: try to add other card types and specify which part of the text on the card is searchable.

The main aim of the project is to enable users to access cards by traditional means (filter by name, type, etc.) but also by performing a semantic search on the card’s description (not on the image). The importance of the input language for this kind of search depends on the embedding model. (In the database, everything is in English.)

The app should be used by anyone interested in the card game (basic user), and by card creators to update the database or make modifications (admin).

Here are the main features

Core Features

F1: Knowledge Base Construction 
Download raw data files
Automatically generate a text description for each card
Convert to vector embeddings using an API 

Insert into the database

F2: Endpoints for browsing/exploring the database 
/cards/{id}: retrieve a card by its unique ID
/cards?name=...: search by exact or partial name
/cards/random: get a random card (useful for testing or fun)

F3: Semantic Search Engine 
Convert the user query into a vector
Perform similarity search in the database
Display results

F4: API and/or CLI Interface 💻
Frontend (how to display them nicely)
Optional features:
Filter by (name, color, power/toughness, type)
Build a deck

Requirements to be met by the target information system (use cases and menu description)

Use cases:
User:

Search a card by type, name, or id; fine-tune the search
Sort the displayed cards by …
Pick a random card, with or without a type filter
Build a deck: add, remove, replace cards; choose a specific format, or check if it respects one, display the deck
Admin:

Create a new card (can users do this?)
See when a card was added
([QUESTION: Is the MTGJSON database updated?] Maybe we can have a conflict between cards added by updates and those added by a user or an admin.)

Menus:

Home
Search
Cards
Deck Builder
...

General Design