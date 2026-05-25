document.addEventListener("DOMContentLoaded", async () => {
    const token = localStorage.getItem("token");

    const container = document.querySelector(".cards-container");
    const formatTitle = document.querySelector(".format-section h1");

    // Headers optionnels avec token si disponible
    const authHeaders = token ? {
        "Authorization": "Bearer " + token,
        "Content-Type": "application/json"
    } : {
        "Content-Type": "application/json"
    };

    /* NORMALIZER : Convertir les propriétés avec _ en début */
    function normalizeFormat(format) {
        return {
            id_format: format._id_format ?? format.id_format,
            format_name: format._format_name ?? format.format_name,
            min_size: format._min_size ?? format.min_size,
            max_size: format._max_size ?? format.max_size,
            max_copies: format._max_copies ?? format.max_copies,
            banned_cards: format._banned_cards ?? format.banned_cards ?? []
        };
    }

    /* FORMAT API */
    async function fetchFormatsList() {
        try {
            const res = await fetch(`${API_URL}/formats/list`, { 
                headers: authHeaders 
            });
            const data = await res.json();
            
            if (!res.ok) {
                console.error("Error fetching formats:", data);
                return [];
            }

            // Normaliser tous les formats
            return Array.isArray(data) ? data.map(normalizeFormat) : [];
        } catch (e) {
            console.error("Error fetching formats:", e);
            return [];
        }
    }

    async function fetchFormatDetails(formatName) {
        try {
            const res = await fetch(`${API_URL}/formats/${formatName}`, { 
                headers: authHeaders 
            });
            
            if (!res.ok) {
                console.error("Error fetching format details");
                return null;
            }

            const data = await res.json();
            return normalizeFormat(data);
        } catch (e) {
            console.error("Error fetching format details:", e);
            return null;
        }
    }

    /* RENDER : FORMAT LIST */
    async function renderFormats() {
        formatTitle.textContent = "Formats";
        formatTitle.style.display = "block";
        container.innerHTML = "<p>Loading formats...</p>";
        
        const formats = await fetchFormatsList();

        container.innerHTML = "";

        if (!formats || formats.length === 0) {
            container.innerHTML = "<p>No formats available.</p>";
            return;
        }

        formats.forEach(format => {
            const div = document.createElement("div");
            div.className = "format-card";

            const bannedCount = format.banned_cards ? format.banned_cards.length : 0;

            div.innerHTML = `
                <div class="format-header">
                    <h3>${format.format_name}</h3>
                    <span class="format-id">ID: ${format.id_format}</span>
                </div>
                <div class="format-info">
                    <div class="format-info-item">
                        <span class="format-info-label">Min Size:</span>
                        <span class="format-info-value">${format.min_size}</span>
                    </div>
                    <div class="format-info-item">
                        <span class="format-info-label">Max Size:</span>
                        <span class="format-info-value">${format.max_size}</span>
                    </div>
                    <div class="format-info-item">
                        <span class="format-info-label">Max Copies:</span>
                        <span class="format-info-value">${format.max_copies}</span>
                    </div>
                </div>
                <div class="format-banned">
                    <div class="format-banned-label">Banned Cards:</div>
                    <div class="format-banned-value">${bannedCount} card${bannedCount !== 1 ? 's' : ''}</div>
                </div>
            `;

            container.appendChild(div);
        });
    }

    // Initial render
    renderFormats();
});