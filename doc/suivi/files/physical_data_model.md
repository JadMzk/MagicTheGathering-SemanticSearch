```mermaid
---
config:
  look: neo
  layout: dagre
---
erDiagram
	direction LR
	USERS {
		integer id_user  ""  
		string hashed_password  ""  
		string user_name  ""  
		string role  ""  
	}
	DECKS {
		integer id_deck  ""  
		integer id_user  ""  
		string id_format  ""  
	}
	DECK_CARDS {
		integer id_deck  ""  
		integer id_card  ""  
		integer quantity  ""  
	}
	CARDS {
		integer id_card  ""
		string id_card_magic "" 
		string card_name  ""  
		string mana_cost  ""  
		float mana_value  ""  
		string keywords  ""  
		string text  ""  
		string power  ""  
		string toughness  ""  
	}
	CARD_TYPES{
		string id_card_magic ""
		integer id_type ""
	}
	CARD_SUPERTYPES{
		string id_card_magic ""
		integer id_supertype ""
	}
	CARD_SUBTYPES{
		string id_card_magic ""
		integer id_subtype ""
	}
	TYPES{
		integer id_type ""
		string type_name
	}
	SUPERTYPES{
		integer id_supertype ""
		string supertype_name
	}
	SUBTYPES{
		integer id_subtype ""
		string subtype_name
	}
	DECKS_FORMATS {
		integer id_format  ""
		string format_name  ""  
		integer min_size  ""  
		integer max_size  ""  
		integer max_copies  ""
	}
	FAVORITES {
		integer id_user  ""  
		integer id_card  ""  
	}
	CARD_EMBEDDINGS {
		integer id_card  ""  
		string embedding_type  ""  
		list vector  ""  
	}
	FORMAT_BANNED_CARDS {
		integer id_format  ""  
		integer id_card  ""  
	}

	USERS||--o{DECKS:"owns"
	DECKS||--o{DECK_CARDS:"contains"
	DECK_CARDS}o--||CARDS:"refers to"
	DECKS}o--||DECKS_FORMATS:"uses"
	FAVORITES}o--||CARDS:"refers to"
	FAVORITES}o--||USERS:"belongs to"
	CARDS||--o{CARD_EMBEDDINGS:"has"
	SUPERTYPES||--o{CARD_SUPERTYPES:"has"
	SUBTYPES||--o{CARD_SUBTYPES:"has"
	TYPES||--o{CARD_TYPES:"has"
	CARDS||--o{CARD_SUPERTYPES:"has"
	CARDS||--o{CARD_SUBTYPES:"has"
	CARDS||--o{CARD_TYPES:"has"
	DECKS_FORMATS||--o{FORMAT_BANNED_CARDS:"bans"
	FORMAT_BANNED_CARDS}o--||CARDS:"refers to"
```
