from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os

load_dotenv()

db_user = os.getenv("POSTGRES_USER")
db_password = os.getenv("POSTGRES_PASSWORD")
db_host = os.getenv("POSTGRES_HOST")
db_name = os.getenv("POSTGRES_DATABASE")

engine = create_engine(
    f'postgresql+psycopg2://{db_user}:{db_password}@{db_host}/{db_name}'
)

sql = text("""
SELECT
    c.id_card_magic,
    t.type_name,
    s.subtype_name
FROM card_types c
JOIN types t ON c.id_type = t.id_type
LEFT JOIN card_subtypes cs ON c.id_card_magic = cs.id_card_magic
LEFT JOIN subtypes s ON cs.id_subtype = s.id_subtype;
""")

with engine.begin() as conn:
    rows = conn.execute(sql).fetchall()

dic_types_subtypes = {}

for _, type_name, subtype_name in rows:
    if type_name not in dic_types_subtypes:
        dic_types_subtypes[type_name] = set()
    if subtype_name:
        dic_types_subtypes[type_name].add(subtype_name)


dic_types_subtypes = {t: sorted(list(subs)) for t, subs in dic_types_subtypes.items()}


# Supertypes
sql_supertypes = text("""
SELECT supertype_name
FROM supertypes;
""")

with engine.begin() as conn:
    supertypes = [row[0] for row in conn.execute(sql_supertypes).fetchall()]

dic_link_types_subtypes = {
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
}


valid_supertypes = ['Legendary', 'Snow', 'Host', 'World', 'Basic', 'Ongoing']
