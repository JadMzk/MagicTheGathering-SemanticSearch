# --- Third-Party Imports ---
import logging
from logging.handlers import TimedRotatingFileHandler
from typing import List, Optional
from collections import Counter
from pathlib import Path as filePath
import tempfile
from datetime import datetime

from fastapi import FastAPI, HTTPException, Query, Depends, status, Path
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

# --- Business Object (BO) Imports ---
from src.business_object.card import Card
from src.business_object.collection import Collection
from src.business_object.registered_user import RegisteredUser
from src.business_object.format import Format
from src.business_object.admin import Admin
from src.business_object.deck import Deck

# --- Data Access Object (DAO) Imports ---
from src.dao.card_dao import CardDAO
from src.dao.deck_dao import DeckDAO
from src.dao.favorite_dao import FavoriteDAO
from src.dao.db_connection import DBConnection
from src.dao.registered_user_dao import RegisteredUserDAO
from src.dao.format_dao import FormatDAO

# --- Service Layer Imports ---
from src.service.favorite_service import FavoriteService
from src.service.registered_user_service import RegisteredUserService
from src.service.search_engine import SearchEngine
from src.service.format_service import FormatService
from src.service.admin_service import AdminService
from src.service.deck_service import DeckService

# --- Utils Import ---
from src.utils.log_utils import get_last_n_lines


# =====================================================
# 1. LOGGING CONFIGURATION (File + Console, Rotation)
# =====================================================

LOG_DIR = "logs"
LOG_FILE = "logs/app.log"

filePath(LOG_DIR).mkdir(exist_ok=True)

logger = logging.getLogger()
logger.setLevel(logging.INFO)

if logger.hasHandlers():
    logger.handlers.clear()

formatter = logging.Formatter(
    fmt="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

# File handler with daily rotation, keep 7 days of logs
file_handler = TimedRotatingFileHandler(
    LOG_FILE,
    when="midnight",
    interval=1,
    backupCount=7,
    encoding="utf-8",
)
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(formatter)

# Console handler
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(formatter)

logger.addHandler(file_handler)
logger.addHandler(console_handler)

# =====================================================
# 2. FASTAPI CONFIGURATION
# =====================================================

app = FastAPI(
    root_path="/proxy/9876",
    title="MagicSearch API",
    description=(
        "REST API for Magic: The Gathering semantic search, "
        "favorites and deck management."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =====================================================
# 3. GLOBAL SERVICES INITIALIZATION
# =====================================================

db_conn = DBConnection()

# DAOs
user_dao = RegisteredUserDAO(db_conn)
favorite_dao = FavoriteDAO(db_conn)
card_dao = CardDAO(db_conn)
format_dao = FormatDAO(db_conn)

# Services
registered_user_service = RegisteredUserService(dao=user_dao)
favorite_service = FavoriteService(favorite_dao)
search_engine = SearchEngine()
format_service = FormatService(format_dao)

deck_dao_instance = DeckDAO(db_conn)
format_dao_instance = FormatDAO(db_conn)
card_dao_instance = CardDAO(db_conn)
favorite_dao_instance = FavoriteDAO(db_conn)

deck_service = DeckService(
    deck_dao_instance,
    format_dao_instance,
    card_dao_instance,
    favorite_dao_instance,
)


# =====================================================
# 4. PYDANTIC SCHEMAS
# =====================================================

class CardInput(BaseModel):
    card_name: str
    mana_cost: str
    mana_value: int
    types: List[str]
    supertypes: List[str]
    subtypes: List[str]
    text: str
    power: str
    toughness: str


class LoginInput(BaseModel):
    username: str = Field(..., description="Username of the user.")
    password: str = Field(..., description="Password of the user.")


class PasswordUpdateInput(BaseModel):
    """Payload for updating the password of the logged-in user."""
    current_password: str = Field(
        ...,
        min_length=6,
        description="Current password of the user (for verification).",
    )
    new_password: str = Field(
        ...,
        min_length=6,
        description="New password to set.",
    )


class LoginResponse(BaseModel):
    status: str = "success"
    message: str = "Login successful."
    access_token: str
    token_type: str = "bearer"
    user_data: dict


class RegisterInput(BaseModel):
    username: str = Field(..., description="Username of the user.")
    password: str = Field(..., description="Password of the user.")


class FormatSchema(BaseModel):
    """Schema for a Format, used for validation and serialization."""
    id_format: Optional[int] = Field(
        None,
        description="Unique identifier of the format.",
    )
    format_name: str = Field(
        ...,
        description="Name of the format (e.g., 'Standard', 'Modern').",
    )
    min_size: int = Field(
        1,
        description="Minimum number of cards required in a valid deck.",
    )
    max_size: int = Field(
        100,
        description="Maximum number of cards allowed in a valid deck.",
    )
    max_copies: int = Field(
        100,
        description=(
            "Maximum number of copies allowed per individual card."
        ),
    )
    banned_cards: Optional[List[int]] = Field(
        None,
        description="List of card IDs banned in this format.",
    )

    class Config:
        from_attributes = True


class FormatSchemaCreateResponse(BaseModel):
    format: FormatSchema
    message: str


class FormatSchemaCreate(BaseModel):
    """Schema for a Format, used for validation and serialization."""
    format_name: str = Field(
        ...,
        description="Name of the format (e.g., 'Standard', 'Modern').",
    )
    min_size: int = Field(
        1,
        description="Minimum number of cards required in a valid deck.",
    )
    max_size: int = Field(
        100,
        description="Maximum number of cards allowed in a valid deck.",
    )
    max_copies: int = Field(
        100,
        description=(
            "Maximum number of copies allowed per individual card."
        ),
    )
    banned_cards: Optional[List[int]] = Field(
        None,
        description="List of card IDs banned in this format.",
    )

    class Config:
        from_attributes = True


class FormatSizeUpdateSchema(BaseModel):
    """Schema used only to update format size constraints."""
    id_format: int = Field(..., description="ID of the format to update.")
    min_size: int = Field(1, description="New minimum deck size.")
    max_size: int = Field(..., description="New maximum deck size.")
    max_copies: int = Field(..., description="New maximum copies per card.")


class UserCreateInput(BaseModel):
    """Schema to create a new user via Admin."""
    username: str = Field(..., min_length=3)
    password: str = Field(..., min_length=6)


class UserResponse(BaseModel):
    """Schema for exposing user information."""
    id_user: int
    username: str
    role: str

    class Config:
        from_attributes = True


class DeckCardInDeck(BaseModel):
    """Represents a card and its quantity in a deck."""
    id_card: int = Field(..., description="Unique identifier of the card.")
    card_name: str = Field(..., description="Card name for display.")
    quantity: int = Field(
        ...,
        ge=1,
        description="Number of copies of this card in the deck.",
    )
    url_image: Optional[str] = Field(
        None,
        description="URL of the card's image (if available).",
    )


class DeckCreateInput(BaseModel):
    """Payload schema for the POST /decks/create endpoint."""
    deck_name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Name of the new deck.",
    )
    id_format: int = Field(
        ...,
        description="ID of the format that the deck must comply with.",
    )
    initial_card_ids: Optional[List[int]] = Field(
        [],
        description=(
            "List of card IDs, including duplicates, to initialize the "
            "deck. Can be empty."
        ),
    )


class DeckResponse(BaseModel):
    """Full structure for a deck returned by the API."""
    id_deck: int = Field(..., description="Unique ID of the deck.")
    deck_name: str
    id_format: int
    id_user: int = Field(..., description="ID of the deck owner.")
    cards: List[DeckCardInDeck] = Field(
        ...,
        description="List of cards grouped with their quantities.",
    )


class DeckListResponse(BaseModel):
    decks: List[DeckResponse]
    total_count: int
    message: Optional[str] = None


class RandomDeckInput(BaseModel):
    """Input schema for the /decks/random endpoint."""
    id_format: int = Field(
        ...,
        description=(
            "ID of the format that the random deck must comply with."
        ),
    )
    deck_name: Optional[str] = Field(
        None,
        description=(
            "Optional name of the deck. Will be generated if missing."
        ),
    )
    max_sample_size: int = Field(
        500,
        ge=1,
        le=5000,
        description="Maximum pool size used to build the random deck.",
    )
    source: str = Field(
        ...,
        description=(
            "'favorites' to use user's favorites, 'global' "
            "for a random sample."
        ),
    )


# =====================================================
# 5. SECURITY DEPENDENCIES
# =====================================================

oauth2_scheme = HTTPBearer()
optional_oauth2_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    token_credentials: HTTPAuthorizationCredentials = Depends(oauth2_scheme),
) -> RegisteredUser:
    """
    Retrieve and validate the session token to get the logged-in user.
    """
    token = token_credentials.credentials
    user = registered_user_service.get_user_by_token(token)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token or expired session.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def get_optional_current_user(
    token_credentials: Optional[HTTPAuthorizationCredentials] = Depends(
        optional_oauth2_scheme
    ),
) -> Optional[RegisteredUser]:
    """
    Same as get_current_user but does not raise if there is no token.
    Returns None if no valid token is provided.
    """
    if token_credentials is None:
        return None

    token = token_credentials.credentials
    user = registered_user_service.get_user_by_token(token)
    return user


def require_admin_role(
    current_user: RegisteredUser = Depends(get_current_user),
):
    """
    Dependency to ensure that the current user has the 'Admin' role.
    """
    if current_user.role != "Admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Only administrators can perform this action.",
        )
    return current_user


def get_admin_service(
    current_user: RegisteredUser = Depends(require_admin_role),
    registered_user_service_dep: RegisteredUserService = Depends(
        lambda: registered_user_service
    ),
    card_dao_dep: CardDAO = Depends(lambda: card_dao),
    format_dao_dep: FormatDAO = Depends(lambda: format_dao),
) -> AdminService:
    """
    Build and return an AdminService instance for the connected admin.
    """
    admin_bo = Admin(
        id_user=current_user.id_user,
        username=current_user.username,
        hashed_password=current_user.hashed_password,
    )

    admin_service_instance = AdminService(
        admin=admin_bo,
        registered_user_service=registered_user_service_dep,
        card_dao=card_dao_dep,
        format_dao=format_dao_dep,
    )

    return admin_service_instance


def get_format_service() -> FormatService:
    return format_service


# =====================================================
# 6. ROOT / HEALTHCHECK
# =====================================================

@app.get("/", tags=["Root"])
def read_root():
    """
    Simple healthcheck + basic information.
    """
    return {
        "status": "ok",
        "message": "MagicSearch API is running.",
        "endpoints_groups": [
            "Auth",
            "Cards",
            "Favorites",
            "Formats",
            "Decks",
            "Admin - Users",
            "Admin - Cards",
            "Admin - Logs",
        ],
    }


# =====================================================
# 7. AUTH ENDPOINTS (PUBLIC)
# =====================================================

@app.post("/login", response_model=LoginResponse, tags=["Auth"])
def login(
    input_data: LoginInput,
    current_user: Optional[RegisteredUser] = Depends(
        get_optional_current_user
    ),
):
    """
    Authenticates a user and returns an access token (UUID) on success.

    If a valid token is already present, the user must logout first.
    """
    if current_user is not None:
        logging.warning(
            "[POST /login] User %s is already logged in.",
            current_user.username,
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "You are already logged in. Please logout before "
                "logging in again."
            ),
        )

    username = input_data.username
    password = input_data.password

    try:
        is_authenticated = registered_user_service.authenticate(
            username, password
        )
        if is_authenticated:
            user_obj = registered_user_service.get_user_by_username(username)
            if user_obj:
                token = registered_user_service.login(username, password)
                logging.info(
                    "[POST /login] Successfully retrieved session token "
                    "for user %s",
                    username,
                )
                return {
                    "status": "success",
                    "message": "Login successful.",
                    "access_token": token,
                    "token_type": "bearer",
                    "user_data": {
                        "id_user": user_obj.id_user,
                        "username": user_obj.username,
                        "role": user_obj.role,
                    },
                }
            raise HTTPException(
                status_code=500,
                detail=(
                    "Internal error: user found, but object retrieval "
                    "failed."
                ),
            )
        raise HTTPException(
            status_code=401, detail="Invalid username or password."
        )
    except HTTPException:
        raise
    except Exception as e:
        logging.error(
            "[POST /login] Error during login for user %s: %s",
            username,
            e,
            exc_info=True,
        )
        raise HTTPException(
            status_code=500,
            detail="Internal server error during login.",
        )


@app.put(
    "/users/me/password",
    tags=["Auth"],
    summary="Update the password of the logged-in user",
)
def update_my_password(
    input_data: PasswordUpdateInput,
    current_user: RegisteredUser = Depends(get_current_user),
):
    """
    Update the password of the currently logged-in user.
    """
    username = current_user.username
    id_user = current_user.id_user

    try:
        is_valid = registered_user_service.authenticate(
            username=username,
            password=input_data.current_password,
        )
    except Exception as e:
        logging.error(
            "[PUT /users/me/password] Error during current password "
            "verification for user %s: %s",
            username,
            e,
            exc_info=True,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal error while verifying current password.",
        )

    if not is_valid:
        logging.warning(
            "[PUT /users/me/password] Invalid current password for user %s",
            username,
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Current password is incorrect.",
        )

    try:
        registered_user_service.update_password(
            id_user=id_user,
            new_password=input_data.new_password,
        )
        logging.info(
            "[PUT /users/me/password] Password successfully updated "
            "for user %s",
            username,
        )

        return {
            "status": "success",
            "message": "Password successfully updated.",
        }

    except Exception as e:
        logging.error(
            "[PUT /users/me/password] Error updating password for user %s: %s",
            username,
            e,
            exc_info=True,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal error while updating password.",
        )


@app.post("/register", tags=["Auth"])
def register_user(
    input_data: RegisterInput,
    current_user: Optional[RegisteredUser] = Depends(
        get_optional_current_user
    ),
):
    """
    Register a new player user in the system.

    If a valid token is already present, the user must logout first.
    """
    if current_user is not None:
        logging.warning(
            "[POST /register] User %s is already logged in.",
            current_user.username,
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "You are already logged in. Please logout before "
                "registering a new account."
            ),
        )

    username = input_data.username
    password = input_data.password
    role = "Player"

    if len(username) < 3 or len(password) < 6:
        logging.warning(
            "[POST /register] Invalid username or password length"
        )
        raise HTTPException(
            status_code=400,
            detail=(
                "Username must contain at least 3 characters and password "
                "at least 6 characters."
            ),
        )

    if registered_user_service.get_user_by_username(username):
        logging.warning(
            "[POST /register] Username already taken: %s", username
        )
        raise HTTPException(
            status_code=409,
            detail=f"Username '{username}' is already taken.",
        )

    try:
        new_user = registered_user_service.insert_user(
            username=username,
            role=role,
            password=password,
        )
        logging.info(
            "[POST /register] Successfully registered %s '%s'",
            role,
            username,
        )
        return {
            "status": "success",
            "message": "Registration successful.",
            "user_data": {
                "id_user": new_user.id_user,
                "username": new_user.username,
                "role": new_user.role,
            },
        }

    except Exception as e:
        logging.error(
            "[POST /register] Error during registration for user %s: %s",
            username,
            e,
            exc_info=True,
        )
        raise HTTPException(
            status_code=500,
            detail="Registration failed due to an internal error.",
        )


@app.get("/read-users-me", tags=["Auth"])
def read_users_me(
    current_user: RegisteredUser = Depends(get_current_user),
):
    """Return basic information about the currently logged-in user."""
    try:
        logging.info(
            "[GET /read-users-me] Successfully returned current user "
            "info for %s",
            current_user.username,
        )
        return {
            "id_user": current_user.id_user,
            "username": current_user.username,
            "role": current_user.role,
        }
    except Exception as e:
        logging.error(
            "[GET /read-users-me] Error reading current user info: %s",
            e,
            exc_info=True,
        )
        raise HTTPException(
            status_code=500,
            detail="Internal server error while reading user info.",
        )


# =====================================================
# 8. CARDS & SEARCH (PUBLIC)
# =====================================================

@app.get("/cards/id/{id}", tags=["Cards"])
def get_card_by_id(id: int):
    """Retrieve a card by its ID."""
    try:
        card = search_engine.search_by_id(id)

        if not card:
            logging.warning(
                "[GET /cards/id/%s] Card with ID %s not found", id, id
            )
            raise HTTPException(
                status_code=404,
                detail=f"Card with ID {id} not found.",
            )

        logging.info("[GET /cards/id/%s] Card found", id)
        return card

    except HTTPException:
        raise
    except Exception as e:
        logging.error(
            "[GET /cards/id/%s] Error retrieving card: %s", id, e,
            exc_info=True,
        )
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while retrieving the card: {str(e)}",
        )


@app.get("/cards/name/{card_name}", tags=["Cards"])
def get_card_by_exact_name(card_name: str):
    """Retrieve a card by its exact name."""
    try:
        card = search_engine.search_by_name(card_name)

        if not card:
            logging.warning(
                "[GET /cards/name] Card '%s' not found", card_name
            )
            raise HTTPException(
                status_code=404,
                detail=f"Card with name '{card_name}' not found.",
            )

        logging.info(
            "[GET /cards/name] Card '%s' found successfully", card_name
        )
        return card

    except HTTPException:
        raise
    except Exception as e:
        logging.error(
            "[GET /cards/name] Error retrieving card '%s': %s",
            card_name,
            e,
            exc_info=True,
        )
        raise HTTPException(
            status_code=500,
            detail=(
                "An error occurred while retrieving the card: "
                f"{str(e)}"
            ),
        )


@app.get("/search", tags=["Cards"])
def search_card(
    query: str = Query(
        ...,
        description=(
            "Describe the card you’re looking for (e.g., "
            "'flying goblin', 'blue dragon')."
        ),
    ),
    number_of_cards: int = Query(
        5,
        ge=1,
        le=500,
        description=(
            "Number of cards to return (default: 5, max: 500)."
        ),
    ),
    embedding_type: str = Query(
        "general",
        description="Embedding type: 'general' or 'description'.",
    ),
):
    """Run semantic search on cards (public endpoint)."""
    try:
        cards_list = search_engine.semantic_search_description(
            query, number_of_cards, embedding_type=embedding_type
        )

        result = []
        for card in cards_list:
            id_card_magic = getattr(card, "id_card_magic", None)
            card_url = None
            if id_card_magic:
                card_url = card_dao.get_url(str(id_card_magic))

            result.append({
                "id_card": getattr(card, "id_card", None),
                "id_card_magic": id_card_magic,
                "card_name": getattr(card, "card_name", None),
                "mana_cost": getattr(card, "mana_cost", None),
                "mana_value": getattr(card, "mana_value", None),
                "supertypes": getattr(card, "supertypes", None),
                "subtypes": getattr(card, "subtypes", None),
                "types": getattr(card, "types", None),
                "text": getattr(card, "text", None),
                "power": getattr(card, "power", None),
                "toughness": getattr(card, "toughness", None),
                "url_image": card_url,
            })

        logging.info(
            "[GET /search] Search completed. Query='%s', returned_cards=%s",
            query,
            len(result),
        )
        return {"results": result}

    except Exception as e:
        logging.error(
            "[GET /search] Error during search: %s", e, exc_info=True
        )
        raise HTTPException(
            status_code=500,
            detail=f"Internal error while searching: {e}",
        )


@app.get("/search_by_parameters", tags=["Cards"])
def search_card_by_parameter(
    parameter: str = Query(
        ...,
        description=(
            "Allowed parameters: id_card, id_card_magic, card_name, "
            "mana_cost, mana_value, text, power, toughness, types, "
            "supertypes, subtypes"
        ),
    ),
    value: str = Query(
        ...,
        description="Value to match for the chosen parameter.",
    ),
    number_of_cards: int = Query(
        5,
        ge=1,
        le=500,
        description=(
            "Number of cards to return (default: 5, max: 500)."
        ),
    ),
):
    """
    Search cards by a specific attribute or linked attribute.
    Works with direct parameters and linked many-to-many parameters.
    """
    try:
        logging.info(
            "[GET /search-by] Searching parameter='%s', value='%s'",
            parameter,
            value,
        )

        cards_list = card_dao.get_by_parameter(parameter, value)

        results = []
        for card in cards_list:
            results.append({
                "id_card": getattr(card, "id_card", None),
                "id_card_magic": getattr(card, "id_card_magic", None),
                "card_name": getattr(card, "card_name", None),
                "mana_cost": getattr(card, "mana_cost", None),
                "mana_value": getattr(card, "mana_value", None),
                "types": getattr(card, "types", None),
                "supertypes": getattr(card, "supertypes", None),
                "subtypes": getattr(card, "subtypes", None),
                "text": getattr(card, "text", None),
                "power": getattr(card, "power", None),
                "toughness": getattr(card, "toughness", None),
            })

        logging.info(
            "[GET /search-by] Completed. Returned results=%s",
            len(results),
        )

        return {"results": results}

    except ValueError as ve:
        logging.warning(
            "[GET /search-by] Bad parameter: %s", ve
        )
        raise HTTPException(status_code=400, detail=str(ve))

    except Exception as e:
        logging.error(
            "[GET /search-by] Internal server error: %s",
            e,
            exc_info=True,
        )
        raise HTTPException(
            status_code=500,
            detail=(
                "Internal error while searching by parameter: "
                f"{e}"
            ),
        )


@app.get("/cards/random", tags=["Cards"])
def get_random_card():
    """Retrieve a random card from the database."""
    try:
        card = search_engine.random()
        logging.info(
            "[GET /cards/random] Random card retrieval successful"
        )
        return card
    except Exception as e:
        logging.error(
            "[GET /cards/random] Error retrieving the random card: %s",
            e,
            exc_info=True,
        )
        raise HTTPException(
            status_code=500,
            detail=f"Internal error while retrieving random card: {e}",
        )


# =====================================================
# 9. FAVORITES (AUTH REQUIRED)
# =====================================================

@app.post(
    "/favorites/add/{id_card}",
    status_code=status.HTTP_200_OK,
    tags=["Favorites"],
)
def add_card_to_favorites(
    id_card: int = Path(
        ...,
        description=(
            "ID of the card to add to the favorites of the logged-in "
            "user."
        ),
    ),
    current_user: RegisteredUser = Depends(get_current_user),
):
    """
    Add a specific card to the favorites of the logged-in user.
    """
    try:
        id_user = current_user.id_user

        was_added = favorite_service.add_card(
            id_user=id_user,
            id_card=id_card,
        )

        if was_added:
            logging.info(
                "[POST /favorites/add] Successfully added card %s to user "
                "%s favorites",
                id_card,
                id_user,
            )
            return {
                "message": (
                    f"Card {id_card} successfully added to favorites."
                )
            }
        logging.warning(
            "[POST /favorites/add] Card %s already in user %s favorites",
            id_card,
            id_user,
        )
        return {
            "message": (
                f"Card {id_card} was already in favorites."
            )
        }

    except Exception as e:
        logging.error(
            "[POST /favorites/add] Error during favorite addition: %s",
            e,
            exc_info=True,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred while adding the favorite: {e}",
        )


@app.get(
    "/favorites/list",
    status_code=status.HTTP_200_OK,
    tags=["Favorites"],
)
def list_user_favorites(
    current_user: RegisteredUser = Depends(get_current_user),
    favorite_service_dep: FavoriteService = Depends(
        lambda: favorite_service
    ),
):
    """
    Retrieve the full list of favorite cards for the logged-in user.
    """
    id_user = current_user.id_user

    try:
        favorites_collection: Optional[
            Collection
        ] = favorite_service_dep.list_items(id_user)

        if favorites_collection is None:
            logging.warning(
                "[GET /favorites/list] No favorites found for user %s",
                id_user,
            )
            return {
                "favorites": [],
                "message": "No favorites found.",
            }

        list_of_cards = []

        for card in favorites_collection.cards:
            id_card_magic = getattr(card, "id_card_magic", None)
            card_url = None
            if id_card_magic:
                card_url = card_dao.get_url(str(id_card_magic))

            list_of_cards.append({
                "id_card": getattr(card, "id_card", None),
                "id_card_magic": id_card_magic,
                "card_name": getattr(card, "card_name", None),
                "mana_cost": getattr(card, "mana_cost", None),
                "mana_value": getattr(card, "mana_value", None),
                "supertypes": getattr(card, "supertypes", None),
                "subtypes": getattr(card, "subtypes", None),
                "types": getattr(card, "types", None),
                "text": getattr(card, "text", None),
                "power": getattr(card, "power", None),
                "toughness": getattr(card, "toughness", None),
                "url_image": card_url,
            })
        logging.info(
            "[GET /favorites/list] Successfully retrieved favorites of "
            "user %s",
            id_user,
        )
        return {
            "favorites": list_of_cards,
            "total_count": len(list_of_cards),
        }

    except Exception as e:
        logging.error(
            "[GET /favorites/list] Error listing favorites for user %s: %s",
            id_user,
            e,
            exc_info=True,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal error while retrieving favorites.",
        )


@app.delete(
    "/favorites/remove/{id_card}",
    status_code=status.HTTP_200_OK,
    tags=["Favorites"],
)
def remove_card_from_favorites(
    id_card: int = Path(
        ...,
        description=(
            "ID of the card to remove from the favorites of the "
            "logged-in user."
        ),
    ),
    current_user: RegisteredUser = Depends(get_current_user),
):
    """
    Remove a card from the favorites of the logged-in user.
    """
    try:
        id_user = current_user.id_user

        was_removed = favorite_service.remove_card(
            id_user=id_user,
            id_card=id_card,
        )

        if was_removed:
            logging.info(
                "[DELETE /favorites/remove] Successfully removed card %s "
                "from user %s favorites",
                id_card,
                id_user,
            )
            return {
                "message": (
                    f"Card {id_card} successfully removed from favorites."
                )
            }
        logging.warning(
            "[DELETE /favorites/remove] Card %s not found in user %s "
            "favorites",
            id_card,
            id_user,
        )
        return {
            "message": (
                f"Card {id_card} was not found in favorites or could "
                "not be removed."
            )
        }

    except Exception as e:
        logging.error(
            "[DELETE /favorites/remove] Error during favorite removal: %s",
            e,
            exc_info=True,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred while removing the favorite: {e}",
        )


# =====================================================
# 10. FORMATS (READ PUBLIC, WRITE ADMIN)
# =====================================================

@app.get(
    "/formats/list",
    tags=["Formats"],
)
def list_all_formats(
    format_service_dep: FormatService = Depends(get_format_service),
):
    """Retrieve the list of all available deck formats."""
    try:
        formats = format_service_dep.get_all_formats()

        if not formats:
            logging.warning(
                "[GET /formats/list] No formats found in database"
            )
            return []

        logging.info(
            "[GET /formats/list] Successfully retrieved formats list"
        )
        return formats

    except Exception as e:
        logging.error(
            "[GET /formats/list] Error while retrieving formats: %s",
            e,
            exc_info=True,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred while retrieving formats: {e}",
        )


@app.get(
    "/formats/{format_name}",
    tags=["Formats"],
)
def get_format(
    format_name: str = Path(..., description="Name of the format"),
    format_service_dep: FormatService = Depends(get_format_service),
):
    """Retrieve a specific format by its name."""
    try:
        deck_format = format_service_dep.get_format_by_name(format_name)

        if deck_format is None:
            logging.warning(
                "[GET /formats/%s] Format '%s' not found",
                format_name,
                format_name,
            )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Format '{format_name}' not found.",
            )

        logging.info(
            "[GET /formats/%s] Successfully retrieved format '%s'",
            format_name,
            format_name,
        )
        return deck_format

    except Exception as e:
        logging.error(
            "[GET /formats/%s] Error while retrieving format: %s",
            format_name,
            e,
            exc_info=True,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred while retrieving the format: {e}",
        )


@app.post(
    "/formats/create",
    status_code=status.HTTP_201_CREATED,
    response_model=FormatSchemaCreateResponse,
    summary="Create a new format (Admin only).",
    tags=["Admin - Formats"],
)
def create_new_format(
    format_data: FormatSchemaCreate,
    current_user: RegisteredUser = Depends(require_admin_role),
    format_service_dep: FormatService = Depends(get_format_service),
):
    """Create a new deck format (Admin only)."""
    banned_cards_bo = []
    if format_data.banned_cards:
        for id_card in format_data.banned_cards:
            banned_cards_bo.append(
                Card(id_card=id_card, card_name="TEMP")
            )

    new_format_bo = Format(
        format_name=format_data.format_name,
        min_size=format_data.min_size,
        max_size=format_data.max_size,
        max_copies=format_data.max_copies,
        banned_cards=banned_cards_bo,
    )
    id_format = format_service_dep.create_format(new_format_bo)

    if id_format is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "Format creation failed. Check logs for more details."
            ),
        )

    logging.info(
        "[POST /formats/create] Format created with id=%s", id_format
    )

    created_format = format_service_dep.get_format_by_id(id_format)
    format_schema = FormatSchema(
        id_format=created_format.id_format,
        format_name=created_format.format_name,
        min_size=created_format.min_size,
        max_size=created_format.max_size,
        max_copies=created_format.max_copies,
        banned_cards=[
            c.id_card for c in (created_format.banned_cards or [])
        ],
    )

    return FormatSchemaCreateResponse(
        message=(
            f"Format '{created_format.format_name}' successfully "
            "created."
        ),
        format=format_schema,
    )


@app.put(
    "/formats/update-sizes",
    response_model=FormatSchema,
    summary=(
        "Update (increase only the size constraints of a format  (Admin only)."
    ),
    tags=["Admin - Formats"],
)
def update_format_sizes(
    format_data: FormatSizeUpdateSchema,
    current_user: RegisteredUser = Depends(require_admin_role),
    format_service_dep: FormatService = Depends(get_format_service),
):
    """
    Update only the size constraints (min_size, max_size, max_copies)
    of an existing format.
    Format name, ID and banned cards remain unchanged.
    """
    existing = format_service_dep.get_format_by_id(format_data.id_format)
    if existing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Format ID {format_data.id_format} not found.",
        )

    updated_format_bo = Format(
        id_format=existing.id_format,
        format_name=existing.format_name,
        min_size=format_data.min_size,
        max_size=format_data.max_size,
        max_copies=format_data.max_copies,
        banned_cards=existing.banned_cards,
    )

    success = format_service_dep.update_format(updated_format_bo)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Update failed. Check business rules or internal errors.",
        )

    logging.info(
        "[PUT /formats/update-sizes] Updated sizes for format id=%s",
        existing.id_format,
    )

    return FormatSchema(
        id_format=existing.id_format,
        format_name=existing.format_name,
        min_size=format_data.min_size,
        max_size=format_data.max_size,
        max_copies=format_data.max_copies,
        banned_cards=[
            c.id_card for c in (updated_format_bo.banned_cards or [])
        ],
    )


@app.delete(
    "/formats/delete/{id_format}",
    status_code=status.HTTP_200_OK,
    summary="Delete a format (Admin only).",
    tags=["Admin - Formats"],
)
def delete_format_by_id(
    id_format: int = Path(..., description="ID of the format to delete."),
    current_user: RegisteredUser = Depends(require_admin_role),
    format_service_dep: FormatService = Depends(get_format_service),
):
    """Delete a specific format by its ID (Admin only)."""
    format_to_delete = Format(
        id_format=id_format,
        format_name="TEMP",
    )

    success = format_service_dep.delete_format(format_to_delete)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Delete failed. Format ID {id_format} not found.",
        )

    logging.info(
        "[DELETE /formats/delete/%s] Format deleted.", id_format
    )
    return {"message": f"Format {id_format} successfully deleted."}


# =====================================================
# 11. ADMIN - USERS
# =====================================================

@app.post(
    "/admin/users/create",
    status_code=status.HTTP_200_OK,
    response_model=UserResponse,
    tags=["Admin - Users"],
    summary="Create a new user (Admin only)",
)
def create_new_user(
    input_data: UserCreateInput,
    admin_service: AdminService = Depends(get_admin_service),
):
    """
    Create a new registered user (Player).
    Requires 'Admin' role.
    """
    try:
        new_user_bo = admin_service.create_user(
            username=input_data.username,
            password=input_data.password,
            role="Player",
        )
        return new_user_bo

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e),
        )
    except Exception as e:
        logging.error(
            "Admin User Creation Error: %s", e, exc_info=True
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"User creation failed: {e}",
        )


@app.get(
    "/admin/users/list",
    response_model=List[UserResponse],
    tags=["Admin - Users"],
    summary="List all registered users (Admin only)",
)
def list_all_users(
    admin_service: AdminService = Depends(get_admin_service),
):
    """
    Retrieve the list of all users (Players and Admins).
    Requires 'Admin' role.
    """
    try:
        users_list = admin_service.list_users()
        return users_list
    except LookupError:
        return []
    except Exception as e:
        logging.error(
            "Admin User List Error: %s", e, exc_info=True
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve users: {e}",
        )


@app.delete(
    "/admin/users/delete/{id_user}",
    status_code=status.HTTP_200_OK,
    tags=["Admin - Users"],
    summary="Delete a user by ID (Admin only)",
)
def delete_user_by_id(
    id_user: int = Path(
        ...,
        ge=1,
        description="ID of the user to delete",
    ),
    admin_service: AdminService = Depends(get_admin_service),
):
    """
    Delete a specific user (Player or Admin) by ID.
    Requires 'Admin' role.
    """
    if id_user == admin_service.admin.id_user:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="An administrator cannot delete their own account.",
        )

    try:
        admin_service.delete_user(id_user)
        return {"message": f"User{id_user} successfully deleted."}

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    except Exception as e:
        logging.error(
            "Admin User Deletion Error: %s", e, exc_info=True
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete user: {e}",
        )


# =====================================================
# 12. ADMIN - CARDS
# =====================================================

@app.post(
    "/admin/cards/add",
    status_code=status.HTTP_201_CREATED,
    tags=["Admin - Cards"],
    summary="Add a new card to the database (Admin only)",
)
def add_new_card(
    card_data: CardInput,
    admin_service: AdminService = Depends(get_admin_service),
):
    """
    Add a new card to the database. Requires 'Admin' role.
    Prevent adding duplicates based on the card name.
    """

    # --- 1. Check if card name already exists ---
    try:
        existing_cards = card_dao.get_by_parameter("card_name", card_data.card_name)

        if existing_cards:
            logging.warning(
                "[POST /admin/cards/add] Card '%s' already exists in DB",
                card_data.card_name,
            )
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"A card with name '{card_data.card_name}' already exists.",
            )

    except Exception as e:
        logging.error(
            "[POST /admin/cards/add] Error while checking existing cards: %s",
            e,
            exc_info=True,
        )
        raise HTTPException(
            status_code=500,
            detail=f"Internal error while checking existing cards: {e}",
        )

    # --- 2. Insert the new card ---
    try:
        new_card_bo = Card(**card_data.model_dump())
        admin_service.add_card(new_card_bo)

        logging.info(
            "[POST /admin/cards/add] Successfully added card '%s'",
            new_card_bo.card_name,
        )
        return {
            "message": (
                f"Card '{new_card_bo.card_name}' successfully added."
            )
        }

    except Exception as e:
        logging.error(
            "[POST /admin/cards/add] Error adding card: %s",
            e,
            exc_info=True,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to add card: {e}",
        )


@app.delete(
    "/admin/cards/remove/{card_id}",
    status_code=status.HTTP_200_OK,
    tags=["Admin - Cards"],
    summary="Remove a card by ID (Admin only)",
)
def remove_existing_card(
    card_id: int = Path(
        ...,
        ge=1,
        description="ID of the card to remove",
    ),
    admin_service: AdminService = Depends(get_admin_service),
):
    """
    Remove a card from the database by its ID. Requires 'Admin' role.
    """
    try:
        admin_service.remove_card(card_id)
        logging.info(
            "[DELETE /admin/cards/remove/%s] Successfully removed card.",
            card_id,
        )
        return {"message": f"Card {card_id} successfully deleted."}
    except LookupError as e:
        logging.warning(
            "[DELETE /admin/cards/remove/%s] Card not found.",
            card_id,
        )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    except Exception as e:
        logging.error(
            "[DELETE /admin/cards/remove/%s] Admin card remove error: %s",
            card_id,
            e,
            exc_info=True,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to remove card: {e}",
        )


# =====================================================
# 13. ADMIN - LOGS
# =====================================================

@app.get(
    "/admin/logs/download",
    tags=["Admin - Logs"],
    summary="Download last N log lines (Admin only)",
)
def download_logs(
    n: int = Query(
        default=100,
        ge=1,
        le=10000,
        description="Number of log lines to download.",
    ),
    admin_service: AdminService = Depends(get_admin_service),
):
    """
    Download the last N log lines as a plain text file.
    Requires 'Admin' role.
    """
    logging.info(
        "[GET /admin/logs/download] Admin requested last %s log lines",
        n,
    )

    try:
        if not filePath(LOG_FILE).exists():
            logging.warning(
                "[GET /admin/logs/download] Log file not found"
            )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Log file not found.",
            )

        last_logs = get_last_n_lines(LOG_FILE, n)

        if not last_logs:
            logging.warning(
                "[GET /admin/logs/download] No log data available"
            )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No log data available.",
            )

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"logs_{timestamp}.txt"

        with tempfile.NamedTemporaryFile(
            mode="w",
            delete=False,
            suffix=".txt",
            encoding="utf-8",
        ) as tmp:
            tmp.writelines(last_logs)
            tmp_path = tmp.name

        logging.info(
            "[GET /admin/logs/download] Successfully created log export "
            "file: %s (%s lines)",
            filename,
            len(last_logs),
        )

        return FileResponse(
            path=tmp_path,
            filename=filename,
            media_type="text/plain",
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            },
        )

    except HTTPException:
        raise
    except Exception as e:
        logging.error(
            "[GET /admin/logs/download] Log download error: %s",
            e,
            exc_info=True,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to download logs: {e}",
        )


# =====================================================
# 14. DECKS (AUTH REQUIRED)
# =====================================================

@app.post(
    "/decks/create",
    status_code=status.HTTP_201_CREATED,
    tags=["Decks"],
    summary=(
        "Create a new deck validated against its format (Auth only)"
    ),
)
def create_new_deck(
    deck_data: DeckCreateInput,
    current_user: RegisteredUser = Depends(get_current_user),
):
    """
    Create a new Deck business object, validate it against its format
    and insert it into the database.
    """
    id_user = current_user.id_user
    card_ids = deck_data.initial_card_ids or []

    try:
        new_deck_bo = deck_service.submit_new_deck(
            id_format=deck_data.id_format,
            id_user=id_user,
            deck_name=deck_data.deck_name,
            card_ids=card_ids,
        )

        if new_deck_bo is None:
            logging.warning(
                "[POST /decks/create] Deck creation error for user %s: "
                "DB insertion failed.",
                id_user,
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Deck insertion in database failed.",
            )

        logging.info(
            "[POST /decks/create] Successfully created deck '%s' "
            "for user %s",
            new_deck_bo.deck_name,
            id_user,
        )
        return {
            "message": (
                f"Deck '{new_deck_bo.deck_name}' successfully created."
            ),
            "id_deck": new_deck_bo.id_deck,
            "deck_name": new_deck_bo.deck_name,
            "id_format": new_deck_bo.id_format,
            "card_count": len(new_deck_bo.cards),
        }

    except ValueError as e:
        logging.warning(
            "[POST /decks/create] Deck creation error for user %s: %s",
            id_user,
            e,
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logging.error(
            "[POST /decks/create] Deck creation error for user %s: %s",
            id_user,
            e,
            exc_info=True,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal error while creating deck.",
        )


@app.post(
    "/decks/{id_deck}/add-card",
    tags=["Decks"],
    summary="Add a card to a deck (Auth only)",
)
def add_card_to_deck(
    id_deck: int = Path(
        ...,
        ge=1,
        description="ID of the deck to update.",
    ),
    id_card: int = Query(
        ...,
        ge=1,
        description="ID of the card to add.",
    ),
    qty: int = Query(
        1,
        ge=1,
        le=100,
        description="Number of copies to add (default: 1).",
    ),
    current_user: RegisteredUser = Depends(get_current_user),
):
    """
    Add a given number of copies of a card to a deck.
    The deck must belong to the logged-in user.
    """
    id_user = current_user.id_user

    deck_bo = deck_service.get_deck(id_deck)
    if deck_bo is None:
        logging.warning(
            "[POST /decks/%s/add-card] Deck not found", id_deck
        )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Deck ID {id_deck} not found.",
        )

    if deck_bo.id_user != id_user:
        logging.warning(
            "[POST /decks/%s/add-card] Access denied for user %s",
            id_deck,
            id_user,
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=(
                "Access denied. This deck does not belong to the "
                "logged-in user."
            ),
        )

    try:
        success = deck_service.add_card(
            deck_bo,
            id_card=id_card,
            qty=qty,
        )

        if not success:
            logging.error(
                "[POST /decks/%s/add-card] DB update failed for user %s, "
                "deck %s",
                id_deck,
                id_user,
                id_deck,
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=(
                    "Database update failed while adding the card "
                    "to the deck."
                ),
            )

        logging.info(
            "[POST /decks/%s/add-card] Successfully added card %s (x%s) "
            "to deck %s (user %s)",
            id_deck,
            id_card,
            qty,
            id_deck,
            id_user,
        )
        return {
            "message": (
                f"Card {id_card} (x{qty}) successfully added to deck "
                f"{id_deck}."
            ),
            "id_deck": id_deck,
            "id_card": id_card,
            "quantity_added": qty,
        }

    except ValueError as e:
        logging.warning(
            "[POST /decks/%s/add-card] Validation error for user %s, "
            "deck %s: %s",
            id_deck,
            id_user,
            id_deck,
            e,
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logging.error(
            "[POST /decks/%s/add-card] Internal error for user %s, "
            "deck %s: %s",
            id_deck,
            id_user,
            id_deck,
            e,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal error while adding card to deck.",
        )


@app.delete(
    "/decks/{id_deck}/remove-card",
    tags=["Decks"],
    summary="Remove a card from a deck (Auth only)",
)
def remove_card_from_deck(
    id_deck: int = Path(
        ...,
        ge=1,
        description="ID of the deck to update.",
    ),
    id_card: int = Query(
        ...,
        ge=1,
        description="ID of the card to remove.",
    ),
    qty: int = Query(
        1,
        ge=1,
        le=100,
        description="Number of copies to remove (default: 1).",
    ),
    current_user: RegisteredUser = Depends(get_current_user),
):
    """
    Remove a given number of copies of a card from a deck.
    The deck must belong to the logged-in user.
    """
    id_user = current_user.id_user

    deck_bo = deck_service.get_deck(id_deck)
    if deck_bo is None:
        logging.warning(
            "[DELETE /decks/%s/remove-card] Deck not found", id_deck
        )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Deck ID {id_deck} not found.",
        )

    if deck_bo.id_user != id_user:
        logging.warning(
            "[DELETE /decks/%s/remove-card] Access denied for user %s",
            id_deck,
            id_user,
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=(
                "Access denied. This deck does not belong to the "
                "logged-in user."
            ),
        )

    try:
        success = deck_service.remove_card(
            deck_bo,
            id_card=id_card,
            qty=qty,
        )

        if not success:
            logging.error(
                "[DELETE /decks/%s/remove-card] DB update failed for "
                "user %s, deck %s",
                id_deck,
                id_user,
                id_deck,
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=(
                    "Database update failed while removing the card "
                    "from the deck."
                ),
            )

        logging.info(
            "[DELETE /decks/%s/remove-card] Successfully removed card %s "
            "(x%s) from deck %s (user %s)",
            id_deck,
            id_card,
            qty,
            id_deck,
            id_user,
        )
        return {
            "message": (
                f"Card {id_card} (x{qty}) successfully removed from "
                f"deck {id_deck}."
            ),
            "id_deck": id_deck,
            "id_card": id_card,
            "quantity_removed": qty,
        }

    except ValueError as e:
        logging.warning(
            "[DELETE /decks/%s/remove-card] Validation error for user %s, "
            "deck %s: %s",
            id_deck,
            id_user,
            id_deck,
            e,
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logging.error(
            "[DELETE /decks/%s/remove-card] Internal error for user %s, "
            "deck %s: %s",
            id_deck,
            id_user,
            id_deck,
            e,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal error while removing card from deck.",
        )


@app.get(
    "/decks/list",
    response_model=DeckListResponse,
    tags=["Decks"],
    summary="List all decks of the logged-in user",
)
def list_user_decks(
    current_user: RegisteredUser = Depends(get_current_user),
):
    """
    Retrieve the list of decks created by the logged-in user,
    grouping cards by quantity for an efficient response.
    """
    id_user = current_user.id_user

    try:
        decks_list_bo: List[Deck] = deck_service.list_items(id_user)

        if not decks_list_bo:
            logging.info(
                "[GET /decks/list] No deck found for user %s", id_user
            )
            return DeckListResponse(
                decks=[],
                total_count=0,
                message="You don't have any decks yet.",
            )

        response_list = []

        for deck in decks_list_bo:
            card_id_to_bo = {c.id_card: c for c in deck.cards}
            card_counts_counter = Counter(c.id_card for c in deck.cards)

            card_details = []
            for id_card, qty in card_counts_counter.items():
                card_bo = card_id_to_bo.get(id_card)

                if card_bo is None:
                    logging.warning(
                        "[GET /decks/list] Card BO not found for ID %s "
                        "in deck %s. Skipping.",
                        id_card,
                        deck.id_deck,
                    )
                    continue

                card_url = None
                id_card_magic = getattr(card_bo, "id_card_magic", None)

                if id_card_magic:
                    try:
                        card_url = card_dao.get_url(str(id_card_magic))
                    except Exception as e:
                        logging.error(
                            "Could not retrieve image for card %s: %s",
                            id_card_magic,
                            e,
                        )

                card_details.append(
                    DeckCardInDeck(
                        id_card=id_card,
                        card_name=card_bo.card_name,
                        quantity=qty,
                        url_image=card_url,
                    )
                )

            response_list.append(
                DeckResponse(
                    id_deck=deck.id_deck,
                    deck_name=deck.deck_name,
                    id_format=deck.id_format,
                    id_user=deck.id_user,
                    cards=card_details,
                )
            )

        logging.info(
            "[GET /decks/list] Successfully found decks for user %s",
            id_user,
        )
        return {
            "decks": response_list,
            "total_count": len(response_list),
        }

    except Exception as e:
        logging.error(
            "[GET /decks/list] Deck list error for user %s: %s",
            id_user,
            e,
            exc_info=True,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal error while retrieving decks.",
        )


@app.get(
    "/decks/{id_deck}",
    response_model=DeckResponse,
    tags=["Decks"],
    summary=(
        "Retrieve details of a specific deck by ID (Auth only)"
    ),
)
def get_deck_details(
    id_deck: int = Path(
        ...,
        ge=1,
        description="ID of the deck to retrieve.",
    ),
    current_user: RegisteredUser = Depends(get_current_user),
):
    """
    Retrieve deck details, including cards, and ensure it belongs
    to the logged-in user.
    """
    id_user = current_user.id_user

    try:
        deck_bo = deck_service.get_deck(id_deck)

        if deck_bo is None:
            logging.warning(
                "[GET /decks/%s] Deck not found", id_deck
            )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Deck ID {id_deck} not found.",
            )

        if deck_bo.id_user != id_user:
            logging.warning(
                "[GET /decks/%s] Access denied for user %s",
                id_deck,
                id_user,
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=(
                    "Access denied. This deck does not belong to the "
                    "logged-in user."
                ),
            )

        card_counts_counter = Counter(c.id_card for c in deck_bo.cards)
        card_details = []

        for id_card, qty in card_counts_counter.items():
            card_bo = next(
                c for c in deck_bo.cards if c.id_card == id_card
            )

            card_url = None
            id_card_magic = getattr(card_bo, "id_card_magic", None)

            if id_card_magic:
                try:
                    card_url = card_dao.get_url(str(id_card_magic))
                except Exception as e:
                    logging.error(
                        "Could not retrieve image for card %s: %s",
                        id_card_magic,
                        e,
                    )

            card_details.append(
                DeckCardInDeck(
                    id_card=id_card,
                    card_name=card_bo.card_name,
                    quantity=qty,
                    url_image=card_url,
                )
            )

        logging.info(
            "[GET /decks/%s] Successfully found deck for user %s",
            id_deck,
            id_user,
        )

        return DeckResponse(
            id_deck=deck_bo.id_deck,
            deck_name=deck_bo.deck_name,
            id_format=deck_bo.id_format,
            id_user=deck_bo.id_user,
            cards=card_details,
        )

    except HTTPException:
        raise
    except Exception as e:
        logging.error(
            "[GET /decks/%s] Deck details error for ID %s: %s",
            id_deck,
            id_deck,
            e,
            exc_info=True,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal error while retrieving deck details.",
        )


@app.post(
    "/decks/random",
    status_code=status.HTTP_201_CREATED,
    tags=["Decks"],
    summary=(
        "Generate, validate and insert a random deck (Auth only)"
    ),
)
def create_random_deck(
    input_data: RandomDeckInput,
    current_user: RegisteredUser = Depends(get_current_user),
):
    """
    1. Specify a source : 'global' or 'favorites' to build your deck from
    2. Generate a random deck that respects the given format and source
    3. Build the Deck business object.
    4. Save (insert and validate) the deck in the database.
    """
    id_user = current_user.id_user
    id_format = input_data.id_format
    deck_name = input_data.deck_name or f"Random Deck - {id_format}"
    source = input_data.source
    max_sample_size = input_data.max_sample_size or 500

    try:
        random_cards_list: List[Card] = deck_service.randomize_deck(
            id_format=id_format,
            source=source,
            id_user=id_user if source == "favorites" else None,
            max_sample_size=max_sample_size,
        )

        if not random_cards_list:
            logging.warning(
                "[POST /decks/random] Random deck generation failed: "
                "empty or too restrictive pool"
            )
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    "Random generation failed. The card pool may be "
                    "empty or too restrictive."
                ),
            )

        deck_to_save = Deck(
            cards=random_cards_list,
            deck_name=deck_name,
            id_format=id_format,
            id_user=id_user,
        )

        deck = deck_service.insert_deck(deck_to_save)

        if deck is None:
            logging.warning(
                "[POST /decks/random] Inserted deck is empty or invalid"
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database error: failed to insert generated deck.",
            )

        logging.info(
            "[POST /decks/random] Successfully generated deck '%s'",
            deck_name,
        )
        return {
            "message": (
                f"Random deck '{deck.deck_name}' successfully "
                "generated and saved."
            ),
            "id_deck": deck.id_deck,
            "id_format": deck.id_format,
            "card_count": len(deck.cards),
            "source": source,
        }

    except ValueError as e:
        logging.warning(
            "[POST /decks/random] Validation error while inserting "
            "deck: %s",
            e,
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logging.error(
            "[POST /decks/random] Random deck creation error for user "
            "%s: %s",
            id_user,
            e,
            exc_info=True,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal error while creating random deck.",
        )


# =====================================================
# 15. RUN APP
# =====================================================

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=9876)
    logging.info("Webservice stopped")
