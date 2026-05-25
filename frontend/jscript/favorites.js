document.addEventListener("DOMContentLoaded", async () => {
    const user = JSON.parse(localStorage.getItem("user"));
    const token = localStorage.getItem("token");
    const container = document.querySelector(".cards-container");

    // Variables de pagination
    let allFavorites = [];
    let currentPage = 1;
    const cardsPerPage = 20;

    if (!user || !token) {
        alert("You must be logged in to view your favorites!");
        window.location.href = "../pages/login.html";
        return;
    }

    /* -------------------------------------------------
       RÉCUPÉRER LES FAVORIS
       GET /favorites/list
    -------------------------------------------------- */
    async function fetchFavoriteCards() {
        try {
            const res = await fetch(`${API_URL}/favorites/list`, {
                headers: {
                    "Authorization": "Bearer " + token
                }
            });

            if (!res.ok) {
                console.error("API error:", res.status, res.statusText);
                return [];
            }

            const data = await res.json();
            console.log("Favorites data received:", data);
            
            // Gérer différents formats de réponse
            if (data.favorites && Array.isArray(data.favorites)) {
                return data.favorites;
            } else if (Array.isArray(data)) {
                return data;
            } else {
                console.warn("Unexpected data format:", data);
                return [];
            }
        } catch (err) {
            console.error("Error fetching favorites:", err);
            return [];
        }
    }

    /* -------------------------------------------------
       SUPPRIMER UN FAVORI
       DELETE /favorites/remove/<id_card>
    -------------------------------------------------- */
    async function removeFavorite(cardId, heartIcon, cardDiv) {
        try {
            const res = await fetch(`${API_URL}/favorites/remove/${cardId}`, {
                method: "DELETE",
                headers: {
                    "Authorization": "Bearer " + token
                }
            });

            const data = await res.json();

            if (!res.ok) {
                alert("Error: " + (data.detail || data.message || "Unable to remove from favorites"));
                return;
            }

            // Retirer la carte de la liste locale
            allFavorites = allFavorites.filter(card => card.id_card !== cardId);
            
            // Rafraîchir l'affichage
            await displayCurrentPage();

        } catch (err) {
            console.error(err);
            alert("Unable to contact the API.");
        }
    }

    /* -------------------------------------------------
       PAGINATION
    -------------------------------------------------- */
    function getTotalPages() {
        return Math.ceil(allFavorites.length / cardsPerPage);
    }

    function getCurrentPageFavorites() {
        const start = (currentPage - 1) * cardsPerPage;
        const end = start + cardsPerPage;
        return allFavorites.slice(start, end);
    }

    function createPaginationControls() {
        const totalPages = getTotalPages();
        
        if (totalPages <= 1) return null;

        const paginationDiv = document.createElement("div");
        paginationDiv.className = "pagination-controls";

        // Bouton Précédent
        const prevBtn = document.createElement("button");
        prevBtn.className = "pagination-btn";
        prevBtn.innerHTML = "← Previous";
        prevBtn.disabled = currentPage === 1;
        prevBtn.onclick = () => {
            if (currentPage > 1) {
                currentPage--;
                displayCurrentPage();
                window.scrollTo({ top: 0, behavior: 'smooth' });
            }
        };
        paginationDiv.appendChild(prevBtn);

        // Info page
        const pageInfo = document.createElement("span");
        pageInfo.className = "pagination-info";
        pageInfo.textContent = `Page ${currentPage} / ${totalPages}`;
        paginationDiv.appendChild(pageInfo);

        // Bouton Suivant
        const nextBtn = document.createElement("button");
        nextBtn.className = "pagination-btn";
        nextBtn.innerHTML = "Next →";
        nextBtn.disabled = currentPage === totalPages;
        nextBtn.onclick = () => {
            if (currentPage < totalPages) {
                currentPage++;
                displayCurrentPage();
                window.scrollTo({ top: 0, behavior: 'smooth' });
            }
        };
        paginationDiv.appendChild(nextBtn);

        return paginationDiv;
    }

    /* -------------------------------------------------
       AFFICHER LA PAGE COURANTE
    -------------------------------------------------- */
    async function displayCurrentPage() {
        container.innerHTML = "";

        if (allFavorites.length === 0) {
            container.innerHTML = "<p>No favorite cards yet. Start adding some!</p>";
            return;
        }

        const pageFavorites = getCurrentPageFavorites();

        pageFavorites.forEach(card => {
            const div = document.createElement("div");
            div.className = "card-container";
            div.dataset.id = card.id_card;

            const img = document.createElement("img");
            img.src = card.url_image || card.url || "https://via.placeholder.com/250x350?text=" + encodeURIComponent(card.card_name);
            img.alt = card.card_name;
            img.onerror = () => { 
                img.src = "https://via.placeholder.com/250x350?text=" + encodeURIComponent(card.card_name);
            };

            const heart = document.createElement("div");
            heart.className = "heart active";
            heart.innerHTML = "❤";
            heart.onclick = (e) => {
                e.stopPropagation();
                if (confirm("Remove this card from favorites?")) {
                    removeFavorite(card.id_card, heart, div);
                }
            };

            // Card ID
            const cardId = document.createElement("div");
            cardId.className = "card-id";
            cardId.textContent = `ID: ${card.id_card}`;

            div.appendChild(img);
            div.appendChild(heart);
            div.appendChild(cardId);

            container.appendChild(div);
        });

        // Ajouter la pagination en bas
        const paginationBottom = createPaginationControls();
        if (paginationBottom) {
            container.appendChild(paginationBottom);
        }
    }

    /* -------------------------------------------------
       AFFICHER LES FAVORIS (INIT)
    -------------------------------------------------- */
    async function renderFavorites() {
        container.innerHTML = "<p>Loading your favorites...</p>";

        allFavorites = await fetchFavoriteCards();
        currentPage = 1;

        await displayCurrentPage();
    }

    renderFavorites();
});