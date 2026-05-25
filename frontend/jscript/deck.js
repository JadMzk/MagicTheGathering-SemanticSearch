document.addEventListener("DOMContentLoaded", async () => {
    const user = JSON.parse(localStorage.getItem("user"));
    const token = localStorage.getItem("token");

    const container = document.querySelector(".cards-container");
    const deckTitle = document.querySelector(".deck-section h1");
    const createDeckBtn = document.querySelector("#create-deck-button");
    const randomDeckBtn = document.querySelector("#random-deck-button");

    // Variables de pagination pour les cartes d'un deck
    let allDeckCards = [];
    let currentCardPage = 1;
    const cardsPerPage = 20;

    // Popups
    const randomPopup = document.getElementById("random-popup");
    const popupClose = document.getElementById("close-popup");
    const popupConfirm = document.getElementById("confirm-random");

    const inputFormat = document.getElementById("random-format");
    const inputName = document.getElementById("random-name");
    const inputSize = document.getElementById("random-size");
    const inputSource = document.getElementById("random-source");

    const createPopup = document.getElementById("create-popup");
    const createClose = document.getElementById("close-create");
    const createConfirm = document.getElementById("confirm-create");

    const inputCreateName = document.getElementById("create-name");
    const inputCreateFormat = document.getElementById("create-format");
    const inputCreateCards = document.getElementById("create-cards");

    // Add Card Popup
    const addCardPopup = document.getElementById("add-card-popup");
    const addCardClose = document.getElementById("close-add-card");
    const addCardConfirm = document.getElementById("confirm-add-card");
    const inputCardId = document.getElementById("add-card-id");
    const inputCardQty = document.getElementById("add-card-qty");

    // Remove Card Popup
    const removeCardPopup = document.getElementById("remove-card-popup");
    const removeCardClose = document.getElementById("close-remove-card");
    const removeCardConfirm = document.getElementById("confirm-remove-card");
    const inputRemoveQty = document.getElementById("remove-card-qty");

    let currentDeckId = null;
    let currentCardId = null;

    if (!user || !token) {
        alert("You must be logged in!");
        window.location.href = "../pages/login.html";
        return;
    }

    const authHeaders = {
        "Authorization": "Bearer " + token,
        "Content-Type": "application/json"
    };

    /* FAVORITES API */
    async function addFavorite(cardId, heartIcon) {
        try {
            const res = await fetch(`${API_URL}/favorites/add/${cardId}`, {
                method: "POST",
                headers: { "Authorization": "Bearer " + token }
            });
            if (!res.ok) return;
            heartIcon.classList.add("active");
        } catch (e) { console.error(e); }
    }

    async function removeFavorite(cardId, heartIcon) {
        try {
            const res = await fetch(`${API_URL}/favorites/remove/${cardId}`, {
                method: "DELETE",
                headers: { "Authorization": "Bearer " + token }
            });
            if (!res.ok) return;
            heartIcon.classList.remove("active");
        } catch (e) { console.error(e); }
    }

    async function fetchFavoritesList() {
        try {
            const res = await fetch(`${API_URL}/favorites/list`, {
                headers: { "Authorization": "Bearer " + token }
            });
            const data = await res.json();
            return res.ok ? data.favorites.map(f => f.id_card) : [];
        } catch {
            return [];
        }
    }

    /* DECK API */
    async function fetchUserDecks() {
        const res = await fetch(`${API_URL}/decks/list`, { headers: authHeaders });
        const data = await res.json();
        return res.ok ? data.decks || [] : [];
    }

    async function fetchDeckDetails(id) {
        const res = await fetch(`${API_URL}/decks/${id}`, { headers: authHeaders });
        return res.ok ? await res.json() : null;
    }

    async function addCardToDeck(deckId, cardId, qty) {
        try {
            const url = `${API_URL}/decks/${deckId}/add-card?id_card=${cardId}&qty=${qty}`;
            const res = await fetch(url, {
                method: "POST",
                headers: authHeaders
            });
            const data = await res.json();
            if (!res.ok) {
                alert(data.detail || "Error adding card");
                return false;
            }
            return true;
        } catch (e) {
            console.error(e);
            alert("Unable to contact API");
            return false;
        }
    }

    async function removeCardFromDeck(deckId, cardId, qty) {
        try {
            const url = `${API_URL}/decks/${deckId}/remove-card?id_card=${cardId}&qty=${qty}`;
            const res = await fetch(url, {
                method: "DELETE",
                headers: authHeaders
            });
            const data = await res.json();
            if (!res.ok) {
                alert(data.detail || "Error removing card");
                return false;
            }
            return true;
        } catch (e) {
            console.error(e);
            alert("Unable to contact API");
            return false;
        }
    }

    async function generateRandomDeck() {
        const body = {
            id_format: Number(inputFormat.value),
            deck_name: inputName.value || "Random Deck",
            max_sample_size: Number(inputSize.value),
            source: inputSource.value
        };

        const res = await fetch(`${API_URL}/decks/random`, {
            method: "POST",
            headers: authHeaders,
            body: JSON.stringify(body)
        });

        const data = await res.json();
        if (!res.ok) { alert(data.detail || "Error"); return; }

        alert(data.message);
        randomPopup.classList.add("hidden");
        renderDecks();
    }

    async function createDeckAPI() {
        const deck_name = inputCreateName.value.trim();
        const id_format = Number(inputCreateFormat.value);
        const initial_card_ids = inputCreateCards.value
            .split(",")
            .map(s => Number(s.trim()))
            .filter(n => !isNaN(n));

        if (!deck_name || !id_format || initial_card_ids.length === 0) {
            alert("Please fill all fields correctly!");
            return;
        }

        const body = {
            deck_name,
            id_format,
            initial_card_ids
        };

        try {
            const res = await fetch(`${API_URL}/decks/create`, {
                method: "POST",
                headers: authHeaders,
                body: JSON.stringify(body)
            });
            const data = await res.json();

            if (!res.ok) {
                alert(data.detail || "Error creating deck");
                return;
            }

            alert("Deck created successfully!");
            createPopup.classList.add("hidden");
            renderDecks();
        } catch (err) {
            console.error(err);
            alert("Unable to contact API");
        }
    }

    /* -------------------------------------------------
       PAGINATION POUR LES CARTES D'UN DECK
    -------------------------------------------------- */
    function getTotalCardPages() {
        return Math.ceil(allDeckCards.length / cardsPerPage);
    }

    function getCurrentPageCards() {
        const start = (currentCardPage - 1) * cardsPerPage;
        const end = start + cardsPerPage;
        return allDeckCards.slice(start, end);
    }

    function createCardPaginationControls() {
        const totalPages = getTotalCardPages();
        
        if (totalPages <= 1) return null;

        const paginationDiv = document.createElement("div");
        paginationDiv.className = "pagination-controls";

        // Bouton Précédent
        const prevBtn = document.createElement("button");
        prevBtn.className = "pagination-btn";
        prevBtn.innerHTML = "← Previous";
        prevBtn.disabled = currentCardPage === 1;
        prevBtn.onclick = () => {
            if (currentCardPage > 1) {
                currentCardPage--;
                displayDeckCardsPage();
                window.scrollTo({ top: 0, behavior: 'smooth' });
            }
        };
        paginationDiv.appendChild(prevBtn);

        // Info page
        const pageInfo = document.createElement("span");
        pageInfo.className = "pagination-info";
        pageInfo.textContent = `Page ${currentCardPage} / ${totalPages}`;
        paginationDiv.appendChild(pageInfo);

        // Bouton Suivant
        const nextBtn = document.createElement("button");
        nextBtn.className = "pagination-btn";
        nextBtn.innerHTML = "Next →";
        nextBtn.disabled = currentCardPage === totalPages;
        nextBtn.onclick = () => {
            if (currentCardPage < totalPages) {
                currentCardPage++;
                displayDeckCardsPage();
                window.scrollTo({ top: 0, behavior: 'smooth' });
            }
        };
        paginationDiv.appendChild(nextBtn);

        return paginationDiv;
    }

    /* RENDER : DECK LIST */
    async function renderDecks() {
        deckTitle.textContent = "My Decks";
        deckTitle.style.display = "block";
        container.innerHTML = "";
        const decks = await fetchUserDecks();

        if (decks.length === 0) {
            container.innerHTML = "<p>No decks yet.</p>";
            return;
        }

        decks.forEach(deck => {
            const div = document.createElement("div");
            div.className = "deck-card";
            div.onclick = () => renderDeckDetails(deck.id_deck);

            div.innerHTML = `
                <h3>${deck.deck_name}</h3>
            `;

            container.appendChild(div);
        });
    }

    /* AFFICHER LES CARTES D'UN DECK AVEC PAGINATION */
    async function displayDeckCardsPage() {
        const grid = document.querySelector(".cards-grid");
        if (!grid) return;

        // Vider la grille
        grid.innerHTML = "";

        const pageCards = getCurrentPageCards();
        const favorites = await fetchFavoritesList();

        pageCards.forEach(card => {
            const box = document.createElement("div");
            box.className = "card-container";

            const img = document.createElement("img");
            img.src = card.url_image;
            img.alt = card.card_name || "Card";

            const heart = document.createElement("div");
            heart.className = "heart";
            heart.innerHTML = "❤";

            if (favorites.includes(card.id_card)) {
                heart.classList.add("active");
            }

            heart.onclick = (e) => {
                e.stopPropagation();
                if (heart.classList.contains("active"))
                    removeFavorite(card.id_card, heart);
                else
                    addFavorite(card.id_card, heart);
            };

            // Card quantity info
            const cardInfo = document.createElement("div");
            cardInfo.className = "card-info";
            cardInfo.textContent = `Qty: ${card.quantity || 1}`;

            // Card controls (add/remove)
            const controls = document.createElement("div");
            controls.className = "card-controls";

            const removeBtn = document.createElement("button");
            removeBtn.textContent = "−";
            removeBtn.className = "card-control-btn remove-btn";
            removeBtn.onclick = async (e) => {
                e.stopPropagation();
                const success = await removeCardFromDeck(currentDeckId, card.id_card, 1);
                if (success) {
                    // Recharger tout le deck pour mettre à jour les données
                    renderDeckDetails(currentDeckId);
                }
            };

            const addBtn = document.createElement("button");
            addBtn.textContent = "+";
            addBtn.className = "card-control-btn add-btn";
            addBtn.onclick = async (e) => {
                e.stopPropagation();
                const success = await addCardToDeck(currentDeckId, card.id_card, 1);
                if (success) {
                    renderDeckDetails(currentDeckId);
                }
            };

            controls.appendChild(removeBtn);
            controls.appendChild(addBtn);

            // Card ID
            const cardId = document.createElement("div");
            cardId.className = "card-id";
            cardId.textContent = `ID: ${card.id_card}`;

            box.appendChild(img);
            box.appendChild(heart);
            box.appendChild(cardInfo);
            box.appendChild(controls);
            box.appendChild(cardId);
            grid.appendChild(box);
        });

        // Ajouter pagination en bas de la grille
        const existingPagination = container.querySelector(".pagination-controls");
        if (existingPagination) {
            existingPagination.remove();
        }

        const paginationBottom = createCardPaginationControls();
        if (paginationBottom) {
            container.appendChild(paginationBottom);
        }
    }

    /* RENDER : DECK DETAILS */
    async function renderDeckDetails(deckId) {
        currentDeckId = deckId;
        currentCardPage = 1;
        deckTitle.style.display = "none";
        container.innerHTML = "";

        const deck = await fetchDeckDetails(deckId);
        if (!deck) { 
            container.innerHTML = "<p>Error loading deck</p>"; 
            return; 
        }

        // Stocker toutes les cartes pour la pagination
        allDeckCards = deck.cards || [];

        // Header section with back button and title
        const header = document.createElement("div");
        header.className = "deck-detail-header";

        const back = document.createElement("button");
        back.textContent = "← Back to Decks";
        back.className = "back-btn";
        back.onclick = renderDecks;

        const titleContainer = document.createElement("div");
        titleContainer.className = "deck-title-container";

        const title = document.createElement("h2");
        title.className = "deck-detail-title";
        title.textContent = deck.deck_name;

        const deckInfo = document.createElement("p");
        deckInfo.className = "deck-detail-info";
        deckInfo.textContent = `${allDeckCards.length} cards • Format: ${deck.format_name || deck.id_format}`;

        const addCardBtn = document.createElement("button");
        addCardBtn.textContent = "+ Add Card";
        addCardBtn.className = "add-card-btn";
        addCardBtn.onclick = () => {
            inputCardId.value = "";
            inputCardQty.value = "1";
            addCardPopup.classList.remove("hidden");
        };

        header.appendChild(back);
        titleContainer.appendChild(title);
        titleContainer.appendChild(deckInfo);
        titleContainer.appendChild(addCardBtn);
        header.appendChild(titleContainer);
        container.appendChild(header);

        // Cards grid
        const grid = document.createElement("div");
        grid.className = "cards-grid";
        container.appendChild(grid);

        // Afficher la première page
        await displayDeckCardsPage();
    }

    /* EVENTS */
    createDeckBtn.onclick = () => createPopup.classList.remove("hidden");
    randomDeckBtn.onclick = () => randomPopup.classList.remove("hidden");

    popupClose.onclick = () => randomPopup.classList.add("hidden");
    popupConfirm.onclick = generateRandomDeck;

    createClose.onclick = () => createPopup.classList.add("hidden");
    createConfirm.onclick = createDeckAPI;

    addCardClose.onclick = () => addCardPopup.classList.add("hidden");
    addCardConfirm.onclick = async () => {
        const cardId = Number(inputCardId.value);
        const qty = Number(inputCardQty.value);

        if (!cardId || isNaN(cardId) || !qty || qty < 1) {
            alert("Please enter valid card ID and quantity");
            return;
        }

        const success = await addCardToDeck(currentDeckId, cardId, qty);
        if (success) {
            alert("Card(s) added successfully!");
            addCardPopup.classList.add("hidden");
            renderDeckDetails(currentDeckId);
        }
    };

    removeCardClose.onclick = () => removeCardPopup.classList.add("hidden");
    removeCardConfirm.onclick = async () => {
        const qty = Number(inputRemoveQty.value);

        if (!qty || qty < 1) {
            alert("Please enter a valid quantity");
            return;
        }

        const success = await removeCardFromDeck(currentDeckId, currentCardId, qty);
        if (success) {
            alert("Card(s) removed successfully!");
            removeCardPopup.classList.add("hidden");
            renderDeckDetails(currentDeckId);
        }
    };

    renderDecks();
});