const container = document.getElementById("results");

// Variables de pagination
let allResults = [];
let currentPage = 1;
const cardsPerPage = 20;

const dic_link_types_subtypes = {
    'Creature': [
        'Advisor', 'Aetherborn', 'Alicorn', 'Alien', 'Ally', 'Angel', 'Antelope', 'Ape',
        'Archer', 'Archon', 'Armadillo', 'Armored', 'Art', 'Artificer', 'Artist', 'Assassin',
        'Assembly-Worker', 'Astartes', 'Athlete', 'Atog', 'Aurochs', 'Autobot', 'Avatar',
        'Azra', 'Background', 'Baddest,', 'Badger', 'Barbarian', 'Bard', 'Basilisk', 'Bat',
        'Bear', 'Beast', 'Beaver', 'Beeble', 'Beholder', 'Berserker', 'Biggest,', 'Bird',
        'Bison', 'Boar', 'Boxer', 'Brainiac', 'Bringer', 'Brushwagg', 'Bureaucrat', "C'tan",
        'Camel', 'Capybara', 'Carrier', 'Cat', 'Centaur', 'Cephalid', 'Chameleon', 'Champion',
        'Chef', 'Chicken', 'Child', 'Chimera', 'Citizen', 'Clamfolk', 'Cleric', 'Clown',
        'Clue', 'Cockatrice', 'Construct', 'Cow', 'Coward', 'Coyote', 'Crab', 'Crocodile',
        'Custodes', 'Cyberman', 'Cyborg', 'Cyclops', 'Dalek', 'Dauthi', 'Deer', 'Demigod',
        'Demon', 'Designer', 'Detective', 'Devil', 'Dinosaur', 'Djinn', 'Doctor', 'Dog',
        'Donkey', 'Dragon', 'Drake', 'Dreadnought', 'Drix', 'Drone', 'Druid', 'Dryad',
        'Dwarf', 'Echidna', 'Efreet', 'Egg', 'Elder', 'Eldrazi', 'Elemental', 'Elemental?',
        'Elephant', 'Elf', 'Elk', 'Elves', 'Employee', 'Equipment', 'Etiquette', 'Eye',
        'Faerie', 'Ferret', 'Fish', 'Flagbearer', 'Food', 'Forest', 'Fox', 'Fractal', 'Frog',
        'Fungus', 'Gamer', 'Gargoyle', 'Giant', 'Gith', 'Glimmer', 'Gnoll', 'Gnome', 'Goat',
        'Goblin', 'God', 'Golem', 'Gorgon', 'Grandchild', 'Gremlin', 'Griffin', 'Guest', 'Gus',
        'Hag', 'Halfling', 'Hamster', 'Harpy', 'Hatificer', 'Hawk', 'Head', 'Hedgehog',
        'Hellion', 'Hero', 'Hippo', 'Hippogriff', 'Homarid', 'Homunculus', 'Horror', 'Horse',
        'Human', 'Human?', 'Hydra', 'Hyena', 'Illusion', 'Imp', 'Incarnation', 'Inquisitor',
        'Insect', 'Island', 'Jackal', 'Jellyfish', 'Judge', 'Juggernaut', 'Kangaroo', 'Kavu',
        'Killbot', 'Kirin', 'Kithkin', 'Knight', 'Kobold', 'Kor', 'Kraken', 'Lady', 'Lamia',
        'Lammasu', 'Leech', 'Lemur', 'Leviathan', 'Lhurgoyf', 'Licid', 'Lizard', 'Lobster',
        'Locus', 'Mammoth', 'Manticore', 'Masticore', 'Mercenary', 'Merfolk', 'Metathran',
        'Mime', 'Minion', 'Minotaur', 'Mite', 'Mole', 'Monger', 'Mongoose', 'Monk', 'Monkey',
        'Moogle', 'Moonfolk', 'Mount', 'Mountain', 'Mouse', 'Mummy', 'Mutant', 'Myr', 'Mystic',
        'Nastiest,', 'Nautilus', 'Necron', 'Nephilim', 'Nightmare', 'Nightstalker', 'Ninja',
        'Noble', 'Noggle', 'Nomad', 'Nymph', 'Octopus', 'Ogre', 'Ooze', 'Orc', 'Orgg', 'Otter',
        'Ouphe', 'Ox', 'Oyster', 'Pangolin', 'Paratrooper', 'Peasant', 'Pegasus', 'Performer',
        'Pest', 'Phelddagrif', 'Phoenix', 'Phyrexian', 'Pilot', 'Pirate', 'Plant', 'Pony',
        'Porcupine', 'Possum', 'Praetor', 'Primarch', 'Processor', 'Proper', 'Qu', 'Rabbit',
        'Raccoon', 'Ranger', 'Rat', 'Rebel', 'Rhino', 'Rigger', 'Robot', 'Rogue', 'Sable',
        'Saga', 'Salamander', 'Samurai', 'Saproling', 'Satyr', 'Scarecrow', 'Scientist',
        'Scorpion', 'Scout', 'Seal', 'Serpent', 'Shade', 'Shaman', 'Shapeshifter', 'Shark',
        'Sheep', 'Ship', 'Shrine', 'Siren', 'Skeleton', 'Skunk', 'Slith', 'Sliver', 'Sloth',
        'Slug', 'Snail', 'Snake', 'Soldier', 'Soltari', 'Spawn', 'Specter', 'Spellshaper',
        'Sphinx', 'Spider', 'Spike', 'Spirit', 'Splinter', 'Sponge', 'Spuzzem', 'Spy', 'Squid',
        'Squirrel', 'Starfish', 'Surrakar', 'Survivor', 'Symbiote', 'Synth', 'Thalakos', 'The',
        'Thopter', 'Thrull', 'Tiefling', 'Time Lord', 'Townsfolk', 'Toy', 'Treasure', 'Tree',
        'Treefolk', 'Trilobite', 'Troll', 'Turtle', 'Tyranid', 'Unicorn', 'Vampire', 'Vampyre',
        'Varmint', 'Vedalken', 'Villain', 'Volver', 'Waiter', 'Wall', 'Walrus', 'Warlock',
        'Warrior', 'Weasel', 'Weird', 'Werewolf', 'Whale', 'Wizard', 'Wolf', 'Wolverine',
        'Wombat', 'Worm', 'Wraith', 'Wrestler', 'Wurm', 'Yeti', 'Zombie', 'Zonian', 'Zubera',
        'and/or', 'of'
    ],
    'Artifact': [
        'Advisor', 'Alien', 'Ally', 'Angel', 'Ape', 'Archer', 'Artificer', 'Assassin',
        'Assembly-Worker', 'Astartes', 'Attraction', 'Autobot', 'Avatar', 'Bard', 'Bear',
        'Beast', 'Beeble', 'Berserker', 'Bird', 'Boar', 'Bobblehead', 'Camel', 'Cat', 'Champion',
        'Chicken', 'Chimera', 'Cleric', 'Clown', 'Clue', 'Construct', 'Contraption', 'Crab',
        'Cyberman', 'Cyborg', 'Dalek', 'Demon', 'Detective', 'Dinosaur', 'Dog', 'Dragon',
        'Drake', 'Dreadnought', 'Drone', 'Egg', 'Eldrazi', 'Elemental', 'Elephant', 'Elf',
        'Elk', 'Equipment', 'Faerie', 'Fish', 'Food', 'Fortification', 'Fox', 'Frog', 'Gargoyle',
        'Gate', 'Giant', 'Gnome', 'Goat', 'Goblin', 'God', 'Golem', 'Griffin', 'Guest', 'Hero',
        'Homunculus', 'Horror', 'Horse', 'Human', 'Hydra', 'Illusion', 'Imp', 'Infinity',
        'Insect', 'Island', 'Jellyfish', 'Juggernaut', 'Key', 'Killbot', 'Kirin', 'Knight',
        'Leech', 'Leviathan', 'Lhurgoyf', 'Licid', 'Lizard', 'Lobster', 'Luxior', 'Masticore',
        'Mercenary', 'Mime', 'Minotaur', 'Mite', 'Mole', 'Monkey', 'Moogle', 'Moonfolk', 'Mutant',
        'Myr', 'Nautilus', 'Necron', 'Ninja', 'Noble', 'Octopus', 'Ogre', 'Pangolin', 'Pest',
        'Phoenix', 'Phyrexian', 'Pilot', 'Pirate', 'Plant', 'Powerstone', 'Processor', 'Rabbit',
        'Rat', 'Rebel', 'Rhino', 'Rigger', 'Robot', 'Rogue', 'Sable', 'Saga', 'Salamander',
        'Samurai', 'Scarecrow', 'Scientist', 'Scorpion', 'Scout', 'Serpent', 'Shaman',
        'Shapeshifter', 'Sheep', 'Ship', 'Siren', 'Slith', 'Sliver', 'Snake', 'Soldier',
        'Spacecraft', 'Spellshaper', 'Sphinx', 'Spider', 'Spirit', 'Squid', 'Squirrel', 'Stone',
        'Synth', 'Thopter', 'Toy', 'Treasure', 'Turtle', 'Unicorn', "Urza's", 'Vedalken',
        'Vehicle', 'Villain', 'Wall', 'Walrus', 'Warrior', 'Wizard', 'Wolf', 'Wraith', 'Wurm',
        'Zombie'
    ],
    'Enchantment': [
        'Archer', 'Archon', 'Aura', 'Avatar', 'Background', 'Bat', 'Beast', 'Bird', 'Boar',
        'Cartouche', 'Case', 'Cat', 'Centaur', 'Chimera', 'Citizen', 'Class', 'Cleric', 'Crab',
        'Curse', 'Cyclops', 'Demigod', 'Demon', 'Dog', 'Dragon', 'Drake', 'Druid', 'Dryad',
        'Eldrazi', 'Elemental', 'Elf', 'Elk', 'Faerie', 'Fish', 'Fox', 'Giant', 'Glimmer',
        'Goblin', 'God', 'Gorgon', 'Griffin', 'Hag', 'Harpy', 'Horror', 'Horse', 'Human',
        'Hydra', 'Illusion', 'Insect', 'Kithkin', 'Knight', 'Lamia', 'Leviathan', 'Lhurgoyf',
        'Lizard', 'Manticore', 'Merfolk', 'Minotaur', 'Monk', 'Moogle', 'Mouse', 'Nautilus',
        'Nightmare', 'Ninja', 'Nymph', 'Otter', 'Ox', 'Phoenix', 'Pirate', 'Quest', 'Raccoon',
        'Rat', 'Realm', 'Rebel', 'Room', 'Rune', 'Saga', 'Samurai', 'Satyr', 'Scout', 'Serpent',
        'Shaman', 'Sheep', 'Shrine', 'Siren', 'Snake', 'Soldier', 'Sphinx', 'Spider', 'Spirit',
        'Squirrel', 'Treefolk', 'Turtle', 'Unicorn', "Urza's", 'Warrior', 'Wizard', 'Wolf',
        'Zombie'
    ],
    'Planeswalker': [
        'Abian', 'Ajani', 'Aminatou', 'Angrath', 'Arlinn', 'Ashiok', 'B.O.B.', 'Bahamut',
        'Basri', 'Bolas', 'Calix', 'Chandra', 'Comet', 'Dack', 'Dakkon', 'Daretti', 'Davriel',
        'Deb', 'Dihada', 'Domri', 'Dovin', 'Duck', 'Dungeon', 'Ellywick', 'Elminster', 'Elspeth',
        'Equipment', 'Ersta', 'Estrid', 'Freyalise', 'Garruk', 'Gideon', 'Grist', 'Guff',
        'Huatli', 'Inzerva', 'Jace', 'Jared', 'Jaya', 'Jeska', 'Kaito', 'Karn', 'Kasmina',
        'Kaya', 'Kiora', 'Koth', 'Liliana', 'Lolth', 'Lukka', 'Luxior', 'Master', 'Minsc',
        'Mordenkainen', 'Nahiri', 'Narset', 'Niko', 'Nissa', 'Nixilis', 'Oko', 'Quintorius',
        'Ral', 'Rowan', 'Saheeli', 'Samut', 'Sarkhan', 'Serra', 'Sivitri', 'Sorin', 'Svega',
        'Szat', 'Tamiyo', 'Tasha', 'Teferi', 'Teyo', 'Tezzeret', 'Tibalt', 'Tyvar', 'Ugin',
        'Urza', 'Venser', 'Vivien', 'Vraska', 'Vronos', 'Wanderer', 'Will', 'Windgrace',
        'Wrenn', 'Xenagos', 'Yanggu', 'Yanling', 'Zariel'
    ],
    'Land': [
        'Cave', 'Cloud', 'Clue', 'Desert', 'Dryad', 'Fish', 'Food', 'Forest', 'Gate', 'Goblin',
        'Island', 'Lair', 'Locus', 'Mine', 'Mountain', 'Omenpath', 'Plains', 'Planet',
        'Power-Plant', 'Saga', 'Sphere', 'Swamp', 'Tower', 'Town', "Ulamog's", "Urza's",
        'Vehicle', 'Wrenn'
    ],
    'Sorcery': ['Arcane', 'Chorus', 'Eldrazi', 'Elemental', 'Elf', 'Giant', 'Goblin', 'Lesson', 'Merfolk', 'Rogue', 'Shapeshifter'],
    'Instant': ['Alien', 'Angel', 'Arcane', 'Chorus', 'Eldrazi', 'Elf', 'Faerie', 'Fire', 'Giant', 'Goblin', 'Horse', 'Kithkin', 'Lesson', 'Rogue', 'Shapeshifter', 'Trap', 'Treefolk', 'Wizard'],
    'Plane': [
        'Alara', 'Alfava Metraxis', 'Amonkhet', 'Amsterdam', 'Androzani Minor', 'Antausia',
        'Apalapucia', 'Arcavios', 'Arkhos', 'Avishkar', 'Azgol', 'Belenon', 'Blind Eternities',
        'Bloomburrow', "Bolas's Meditation Realm", 'Capenna', 'Chicago', 'Clamhattan', 'Cridhe',
        'Darillium', 'Dominaria', 'Duskmourn', 'Earth', 'Echoir', 'Eldraine', 'Equilor', 'Ergamon',
        'Fabacin', 'Fiora', 'Foldaria', 'Foundations', 'Gallifrey', 'Gargantikar', 'Gobakhan',
        'Hell', 'Horsehead Nebula', 'Ikoria', 'Innistrad', 'Iquatana', 'Ir', 'Ixalan', 'Kaldheim',
        'Kamigawa', 'Kandoka', 'Karsus', 'Kephalai', 'Kinshala', 'Kolbahan', 'Kylem', 'Kyneth',
        'Las Vegas', 'Lorwyn', 'Luvion', 'MagicCon', 'Mars', 'Mercadia', 'Mirrodin', 'Moag',
        'Mongseng', 'Moon', 'Muraganda', 'Necros', 'New Earth', 'New Phyrexia', "Outside Mutter's Spiral",
        'Phyrexia', 'Pyrulea', 'Rabiah', 'Rath', 'Ravnica', 'Regatha', 'Secret Lair', 'Segovia',
        'Serra’s Realm', 'Shadowmoor', 'Shandalar', 'Shenmeng', 'Skaro', 'Spacecraft', 'Tarkir',
        'The Abyss', 'The Dalek Asylum', 'The Library', 'Theros', 'Thunder Junction', 'Time',
        'Trenzalore', 'Ulgrotha', 'Universia Beyondia', 'Unknown Planet', 'Valla', 'Vryn',
        'Wildfire', 'Xerex', 'Zendikar', 'Zhalfir'
    ],
    'Kindred': ['Aura', 'Demon', 'Dragon', 'Eldrazi', 'Elemental', 'Elf', 'Equipment', 'Faerie', 'Giant', 'Goblin', 'Kithkin', 'Lhurgoyf', 'Merfolk', 'Rebel', 'Rogue', 'Shaman', 'Shapeshifter', 'Soldier', 'Treefolk', 'Warrior', 'Wizard'],
    'Eaturecray': ['Igpay'],
    'Hero': ['Equipment'],
    'Universewalker': ['Byode'],
    'Tribal': ['Angel', 'Elemental'],
    'Battle': ['Control', 'Point', 'Siege'],
    'Conspiracy': ['Mission', 'Secret'],
    'Token': ['Construct'],
    'Summon': ['Dinosaur', 'Specter'],
    'Elemental': ['Fire'],
    'pLAnE': ['LaIR', 'sECreT'],
    'Scheme': [],
    'Vanguard': [],
    'Stickers': [],
    'Phenomenon': [],
    'Legend': [],
    'Jaguar': [],
    'Phenome-nom': [],
    'Dragon': [],
    'Dungeon': [],
    'instant': [],
    'Wolf': [],
    'Goblin': [],
    'Knights': [],
    'Licid': [],
    'Poly': []
};

const valid_supertypes = ['Legendary', 'Snow', 'Host', 'World', 'Basic', 'Ongoing'];

/* -------------------------------------------------
   UTILITAIRES FAVORITES
-------------------------------------------------- */
async function fetchFavoriteIds() {
    const token = localStorage.getItem("token");
    if (!token) return [];

    try {
        const res = await fetch(`${API_URL}/favorites/list`, {
            headers: { "Authorization": "Bearer " + token }
        });

        if (!res.ok) return [];

        const data = await res.json();
        const favorites = data.favorites || [];

        return favorites.map(f => {
            if (typeof f === "object" && f !== null) {
                return String(f.id_card ?? f.card_id ?? f.id ?? "");
            }
            return String(f);
        }).filter(id => id !== "");
    } catch (err) {
        console.error("Impossible de récupérer les favoris :", err);
        return [];
    }
}

async function addFavorite(cardId, heart) {
    const token = localStorage.getItem("token");
    if (!token) {
        alert("You must be logged in to manage favorites.");
        if (heart) heart.classList.remove("active");
        return false;
    }

    try {
        const res = await fetch(`${API_URL}/favorites/add/${cardId}`, {
            method: "POST",
            headers: { "Authorization": "Bearer " + token }
        });

        if (!res.ok) {
            if (heart) heart.classList.remove("active");
            const data = await res.json().catch(() => ({}));
            console.error("Erreur API add favorite:", data);
            alert("Server error adding favorite");
            return false;
        }

        return true;
    } catch (err) {
        console.error("Erreur réseau add favorite:", err);
        if (heart) heart.classList.remove("active");
        alert("Unable to contact API to add favorite");
        return false;
    }
}

async function removeFavorite(cardId, heart, isFavoritesPage = false, cardDiv = null) {
    const token = localStorage.getItem("token");
    if (!token) {
        alert("You must be logged in to manage favorites.");
        if (heart) heart.classList.add("active");
        return false;
    }

    try {
        const res = await fetch(`${API_URL}/favorites/remove/${cardId}`, {
            method: "DELETE",
            headers: { "Authorization": "Bearer " + token }
        });

        const data = await res.json().catch(() => ({}));

        if (!res.ok || (data.status && data.status !== "success" && !data.message === undefined)) {
            console.error("Erreur API remove favorite:", data);
            if (heart) heart.classList.add("active");
            alert("Error removing favorite");
            return false;
        }

        if (isFavoritesPage && cardDiv) {
            cardDiv.remove();
            const wrapper = document.querySelector(".cards-container") || container;
            if (wrapper && wrapper.children.length === 0) {
                wrapper.innerHTML = "<p>No favorite cards yet.</p>";
            }
        } else if (heart) {
            heart.classList.remove("active");
        }

        return true;
    } catch (err) {
        console.error("Erreur réseau remove favorite:", err);
        if (heart) heart.classList.add("active");
        alert("Unable to contact API to remove favorite");
        return false;
    }
}

/* -------------------------------------------------
   UI: messages
-------------------------------------------------- */
function showMessage(msg, type = "info") {
    container.innerHTML = `<p class="msg-${type}">${msg}</p>`;
}

/* -------------------------------------------------
   PAGINATION
-------------------------------------------------- */
function getTotalPages() {
    return Math.ceil(allResults.length / cardsPerPage);
}

function getCurrentPageResults() {
    const start = (currentPage - 1) * cardsPerPage;
    const end = start + cardsPerPage;
    return allResults.slice(start, end);
}

function createPaginationControls() {
    const totalPages = getTotalPages();
    
    if (totalPages <= 1) return null;

    const paginationDiv = document.createElement("div");
    paginationDiv.className = "pagination-controls";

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

    const pageInfo = document.createElement("span");
    pageInfo.className = "pagination-info";
    pageInfo.textContent = `Page ${currentPage} / ${totalPages}`;
    paginationDiv.appendChild(pageInfo);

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
   AFFICHAGE DES CARTES (avec pagination)
-------------------------------------------------- */
async function displayCurrentPage() {
    container.innerHTML = "";

    const pageResults = getCurrentPageResults();
    const favoriteIds = await fetchFavoriteIds();
    const favSet = new Set(favoriteIds);

    for (let carte of pageResults) {
        const imgUrl = carte.url || carte.url_image || "";

        const div = document.createElement("div");
        div.className = "card-container";
        div.dataset.id = carte.id_card;

        const img = document.createElement("img");
        img.src = imgUrl || "https://via.placeholder.com/250x350?text=" + encodeURIComponent(carte.card_name);
        img.alt = carte.card_name || "";
        img.onerror = () => { img.style.display = "none"; };

        const heart = document.createElement("div");
        heart.className = "heart";
        heart.innerHTML = "❤";

        const idStr = String(carte.id_card);
        if (favSet.has(idStr)) heart.classList.add("active");

        heart.onclick = async (e) => {
            e.stopPropagation();
            if (!localStorage.getItem("token")) {
                alert("You must be logged in to manage favorites.");
                return;
            }

            const isAdding = !heart.classList.contains("active");
            heart.classList.toggle("active", isAdding);

            if (isAdding) {
                const ok = await addFavorite(carte.id_card, heart);
                if (!ok) return;
                favSet.add(idStr);
            } else {
                const ok = await removeFavorite(carte.id_card, heart, false, div);
                if (!ok) return;
                favSet.delete(idStr);
            }
        };

        const cardId = document.createElement("div");
        cardId.className = "card-id";
        cardId.textContent = `ID: ${carte.id_card}`;

        div.appendChild(img);
        div.appendChild(heart);
        div.appendChild(cardId);
        container.appendChild(div);
    }

    const paginationBottom = createPaginationControls();
    if (paginationBottom) {
        container.appendChild(paginationBottom);
    }
}

async function displayResults(resultats) {
    allResults = resultats || [];
    currentPage = 1;

    if (allResults.length === 0) {
        showMessage("No results found. Try another search!");
        return;
    }

    await displayCurrentPage();
}

/* -------------------------------------------------
   COLLECTE DES FILTRES AVANCÉS
-------------------------------------------------- */
function getSelectedFilters() {
    const filters = {
        types: [],
        subtypes: [],
        supertypes: []
    };

    // Récupérer les types sélectionnés
    document.querySelectorAll('.types-container input[type="checkbox"]:checked').forEach(checkbox => {
        filters.types.push(checkbox.value);
    });

    // Récupérer les subtypes sélectionnés
    document.querySelectorAll('.subtypes-container input[type="checkbox"]:checked').forEach(checkbox => {
        filters.subtypes.push(checkbox.value);
    });

    // Récupérer les supertypes sélectionnés
    document.querySelectorAll('.supertypes-container input[type="checkbox"]:checked').forEach(checkbox => {
        filters.supertypes.push(checkbox.value);
    });

    return filters;
}

/* -------------------------------------------------
   RECHERCHE API AVEC FILTRES
-------------------------------------------------- */
async function handleSearch() {
    const query = document.getElementById("search-input").value.trim();
    const nb = Number(document.getElementById("nb-cartes").value || 20);

    if (!query) { 
        alert("Please enter a search term."); 
        return; 
    }

    const filters = getSelectedFilters();
    const hasFilters = filters.types.length > 0 || filters.subtypes.length > 0 || filters.supertypes.length > 0;
    
    console.log("Search query:", query);
    console.log("Number of cards:", nb);
    console.log("Filters:", filters);
    console.log("Has filters:", hasFilters);
    
    showMessage(`🔍 Searching for ${nb} cards...`);

    try {
        let results = [];
        
        // Si aucun filtre avancé, utiliser l'endpoint /search simple
        if (!hasFilters) {
            const url = `${API_URL}/search?query=${encodeURIComponent(query)}&number_of_cards=${nb}`;
            console.log("Fetching URL:", url);
            
            const response = await fetch(url);
            console.log("Response status:", response.status);
            
            if (!response.ok) {
                const errorText = await response.text();
                console.error("Error response:", errorText);
                return showMessage(`❌ Server error: ${response.status}`, "error");
            }
            
            const data = await response.json();
            console.log("Response data:", data);
            results = data.results || [];
        } 
        // Si des filtres sont présents, utiliser une approche combinée
        else {
            console.log("Searching with filters...");
            results = await searchWithFilters(query, nb, filters);
        }

        console.log("Final results count:", results.length);

        if (!Array.isArray(results) || results.length === 0) {
            return showMessage("❌ No results found with these criteria.", "error");
        }

        await displayResults(results);
    } catch (e) {
        console.error("Search error details:", e);
        console.error("Error stack:", e.stack);
        showMessage(`❌ Unable to contact the API: ${e.message}`, "error");
    }
}

/* -------------------------------------------------
   RECHERCHE AVEC FILTRES COMBINÉS
-------------------------------------------------- */
async function searchWithFilters(query, nb, filters) {
    console.log("searchWithFilters called with:", { query, nb, filters });
    
    // Stratégie : Faire la recherche principale + filtrer côté client + valider avec search_by_parameters
    
    // 1. Recherche principale avec plus de résultats pour avoir de la marge
    const searchLimit = Math.min(nb * 3, 500);
    const mainUrl = `${API_URL}/search?query=${encodeURIComponent(query)}&number_of_cards=${searchLimit}`;
    console.log("Main search URL:", mainUrl);
    
    const mainResponse = await fetch(mainUrl);
    console.log("Main response status:", mainResponse.status);
    
    if (!mainResponse.ok) {
        const errorText = await mainResponse.text();
        console.error("Main search error:", errorText);
        throw new Error(`Search error: ${mainResponse.status}`);
    }
    
    const mainData = await mainResponse.json();
    console.log("Main search returned:", mainData.results?.length || 0, "cards");
    
    let cards = mainData.results || [];
    
    // 2. Filtrage côté client pour réduire le nombre de requêtes API
    console.log("Filtering locally...");
    cards = filterCardsLocally(cards, filters);
    console.log("After local filtering:", cards.length, "cards");
    
    // 3. Si on a assez de résultats après filtrage local, on retourne
    if (cards.length >= nb) {
        console.log("Enough results from local filtering");
        return cards.slice(0, nb);
    }
    
    // 4. Sinon, on fait des recherches par paramètres pour compléter
    console.log("Need more results, searching by filters API...");
    const additionalCards = await searchByFiltersAPI(filters, nb - cards.length);
    console.log("Additional cards found:", additionalCards.length);
    
    // 5. Fusionner les résultats en évitant les doublons
    const cardIds = new Set(cards.map(c => c.id_card));
    additionalCards.forEach(card => {
        if (!cardIds.has(card.id_card)) {
            cards.push(card);
            cardIds.add(card.id_card);
        }
    });
    
    console.log("Total cards after merging:", cards.length);
    return cards.slice(0, nb);
}

/* -------------------------------------------------
   FILTRAGE LOCAL DES CARTES
-------------------------------------------------- */
function filterCardsLocally(cards, filters) {
    console.log("filterCardsLocally - Input:", cards.length, "cards");
    console.log("Filters to apply:", filters);
    
    // Log la structure d'une carte exemple
    if (cards.length > 0) {
        console.log("Example card structure:", cards[0]);
    }
    
    const filtered = cards.filter(card => {
        // Vérifier les types
        if (filters.types.length > 0) {
            const cardTypes = parseCardTypes(card.types || card.type_line || '');
            
            const hasMatchingType = filters.types.some(type => 
                cardTypes.some(ct => ct.toLowerCase() === type.toLowerCase())
            );
            if (!hasMatchingType) {
                return false;
            }
        }
        
        // Vérifier les supertypes
        if (filters.supertypes.length > 0) {
            const cardSupertypes = parseCardTypes(card.supertypes || '');
            
            const hasMatchingSupertype = filters.supertypes.some(supertype => 
                cardSupertypes.some(cs => cs.toLowerCase() === supertype.toLowerCase())
            );
            if (!hasMatchingSupertype) {
                return false;
            }
        }
        
        // Vérifier les subtypes
        if (filters.subtypes.length > 0) {
            const cardSubtypes = parseCardTypes(card.subtypes || '');
            
            const hasMatchingSubtype = filters.subtypes.some(subtype => 
                cardSubtypes.some(cs => cs.toLowerCase() === subtype.toLowerCase())
            );
            if (!hasMatchingSubtype) {
                return false;
            }
        }
        
        return true;
    });
    
    console.log("filterCardsLocally - Output:", filtered.length, "cards");
    return filtered;
}

/* -------------------------------------------------
   PARSER LES TYPES DE CARTE
-------------------------------------------------- */
function parseCardTypes(typeString) {
    if (!typeString) return [];
    
    // Si c'est déjà un array, le retourner directement
    if (Array.isArray(typeString)) {
        return typeString.map(t => String(t).trim()).filter(t => t.length > 0);
    }
    
    // Convertir en string si ce n'est pas le cas
    const str = String(typeString);
    
    // Gère les formats : "Legendary Creature — Human Wizard" ou "Creature - Human"
    return str
        .split(/[—\-]/)
        .flatMap(part => part.split(' '))
        .map(t => t.trim())
        .filter(t => t.length > 0);
}

/* -------------------------------------------------
   RECHERCHE PAR FILTRES API
-------------------------------------------------- */
async function searchByFiltersAPI(filters, needed) {
    const allResults = [];
    const seenIds = new Set();
    
    // Chercher par types
    for (const type of filters.types) {
        if (allResults.length >= needed) break;
        const typeResults = await searchByParameter('types', type, needed);
        typeResults.forEach(card => {
            if (!seenIds.has(card.id_card)) {
                allResults.push(card);
                seenIds.add(card.id_card);
            }
        });
    }
    
    // Chercher par supertypes
    for (const supertype of filters.supertypes) {
        if (allResults.length >= needed) break;
        const supertypeResults = await searchByParameter('supertypes', supertype, needed);
        supertypeResults.forEach(card => {
            if (!seenIds.has(card.id_card)) {
                allResults.push(card);
                seenIds.add(card.id_card);
            }
        });
    }
    
    // Chercher par subtypes
    for (const subtype of filters.subtypes) {
        if (allResults.length >= needed) break;
        const subtypeResults = await searchByParameter('subtypes', subtype, needed);
        subtypeResults.forEach(card => {
            if (!seenIds.has(card.id_card)) {
                allResults.push(card);
                seenIds.add(card.id_card);
            }
        });
    }
    
    return allResults;
}

/* -------------------------------------------------
   RECHERCHE PAR UN PARAMÈTRE UNIQUE
-------------------------------------------------- */
async function searchByParameter(parameter, value, limit = 100) {
    try {
        const url = `${API_URL}/search_by_parameters?parameters=${parameter}&value=${encodeURIComponent(value)}&number_of_cards=${limit}`;
        const response = await fetch(url);
        
        if (response.ok) {
            const data = await response.json();
            return data.results || [];
        }
    } catch (err) {
        console.error(`Error searching by ${parameter}=${value}:`, err);
    }
    return [];
}

/* -------------------------------------------------
   INITIALISATION DES FILTRES
-------------------------------------------------- */
function initializeFilters() {
    // Initialiser les types - PRENDRE TOUS LES TYPES DU DICTIONNAIRE
    const typesContainer = document.querySelector('.types-container');
    const allTypes = Object.keys(dic_link_types_subtypes);
    
    // Trier alphabétiquement pour une meilleure lisibilité
    allTypes.sort().forEach(type => {
        const label = document.createElement('label');
        label.className = 'filter-option';
        label.innerHTML = `
            <input type="checkbox" value="${type}">
            <span>${type}</span>
        `;
        typesContainer.appendChild(label);
        
        // Événement pour mettre à jour les subtypes
        label.querySelector('input').addEventListener('change', updateSubtypes);
    });

    // Initialiser les supertypes
    const supertypesContainer = document.querySelector('.supertypes-container');
    valid_supertypes.forEach(supertype => {
        const label = document.createElement('label');
        label.className = 'filter-option';
        label.innerHTML = `
            <input type="checkbox" value="${supertype}">
            <span>${supertype}</span>
        `;
        supertypesContainer.appendChild(label);
    });
}

function updateSubtypes() {
    const subtypesContainer = document.querySelector('.subtypes-container');
    subtypesContainer.innerHTML = '';
    
    // Récupérer les types sélectionnés
    const selectedTypes = [];
    document.querySelectorAll('.types-container input[type="checkbox"]:checked').forEach(checkbox => {
        selectedTypes.push(checkbox.value);
    });
    
    // Si aucun type sélectionné, ne rien afficher
    if (selectedTypes.length === 0) {
        return;
    }
    
    // Collecter tous les subtypes disponibles pour les types sélectionnés
    const allSubtypes = new Set();
    selectedTypes.forEach(type => {
        if (dic_link_types_subtypes[type]) {
            dic_link_types_subtypes[type].forEach(subtype => allSubtypes.add(subtype));
        }
    });
    
    // Trier et afficher les subtypes
    const sortedSubtypes = Array.from(allSubtypes).sort();
    sortedSubtypes.forEach(subtype => {
        const label = document.createElement('label');
        label.className = 'filter-option';
        label.innerHTML = `
            <input type="checkbox" value="${subtype}">
            <span>${subtype}</span>
        `;
        subtypesContainer.appendChild(label);
    });
}

/* -------------------------------------------------
   EVENT HANDLERS
-------------------------------------------------- */
document.getElementById("search-input").addEventListener("keydown", e => {
    if (e.key === "Enter") handleSearch();
});

document.querySelector(".arrow-up").onclick = () => {
    const input = document.getElementById("nb-cartes");
    const val = Number(input.value);
    if (val < 100) input.value = val + 1;
};

document.querySelector(".arrow-down").onclick = () => {
    const input = document.getElementById("nb-cartes");
    const val = Number(input.value);
    if (val > 1) input.value = val - 1;
};

function goHome() { 
    window.location.href = "../index.html"; 
}

function toggleAdvanced() {
    const sec = document.getElementById("advanced-options");
    const btn = document.querySelector(".advanced-btn");
    sec.classList.toggle("show");
    btn.classList.toggle("open");
}

function toggleParam(name) {
    const cont = document.querySelector(`.${name}-container`);
    const group = cont?.closest('.param-group');
    if (!cont || !group) return;
    
    cont.classList.toggle("open");
    group.classList.toggle("open");
}

/* -------------------------------------------------
   RESET FILTERS
-------------------------------------------------- */
function resetFilters() {
    // Décocher toutes les checkboxes des types
    document.querySelectorAll('.types-container input[type="checkbox"]:checked').forEach(checkbox => {
        checkbox.checked = false;
    });
    
    // Décocher toutes les checkboxes des supertypes
    document.querySelectorAll('.supertypes-container input[type="checkbox"]:checked').forEach(checkbox => {
        checkbox.checked = false;
    });
    
    // Vider les subtypes et remettre le message par défaut
    const subtypesContainer = document.querySelector('.subtypes-container');
    subtypesContainer.innerHTML = `
        <p style="color: #888; text-align: center; padding: 1rem; font-size: 0.9rem;">
            Select one or more card types first
        </p>
    `;
    
    // Animation de confirmation
    const resetBtn = document.querySelector('.reset-filters-btn');
    if (resetBtn) {
        resetBtn.style.transform = 'rotate(360deg)';
        setTimeout(() => {
            resetBtn.style.transform = 'rotate(0deg)';
        }, 600);
    }
    
    console.log("Filters reset!");
}

/* -------------------------------------------------
   INIT - LOAD RESULTS FROM LOCALSTORAGE
-------------------------------------------------- */
document.addEventListener("DOMContentLoaded", async () => {
    // Initialiser les filtres avancés
    initializeFilters();
    
    const storedResults = localStorage.getItem("searchResults");
    const lastQuery = localStorage.getItem("lastQuery");
    
    if (storedResults) {
        try {
            const results = JSON.parse(storedResults);
            
            if (lastQuery) {
                const searchInput = document.getElementById("search-input");
                if (searchInput) {
                    searchInput.value = lastQuery;
                }
            }
            
            await displayResults(results);

            localStorage.removeItem("searchResults");
            localStorage.removeItem("lastQuery");
            
        } catch (err) {
            console.error("Error parsing stored results:", err);
            showMessage("❌ Error loading search results.", "error");
        }
    } else {
        showMessage("No search results. Please use the search bar above.", "info");
    }
});