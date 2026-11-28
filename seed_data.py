from sqlalchemy import text
from sqlalchemy.orm import Session
from models import Question, Result, User

CATEGORIES = [
    {
        "id": "mix",
        "name": "Mega Mix",
        "emoji": "🎲",
        "tagline": "Surprise questions from every world!",
        "color": "#ff6b4a",
    },
    {
        "id": "animals",
        "name": "Animals & Nature",
        "emoji": "🐾",
        "tagline": "Jungle beasts, ocean friends & wild plants",
        "color": "#16a34a",
    },
    {
        "id": "space",
        "name": "Space & Stars",
        "emoji": "🚀",
        "tagline": "Planets, galaxies, moons & astronauts",
        "color": "#0284c7",
    },
    {
        "id": "science",
        "name": "Science Lab",
        "emoji": "🔬",
        "tagline": "Cool experiments, human body & physics",
        "color": "#0d9488",
    },
    {
        "id": "math",
        "name": "Math & Logic",
        "emoji": "🧮",
        "tagline": "Number puzzles, shapes & brain teasers",
        "color": "#eab308",
    },
    {
        "id": "world",
        "name": "World Explorer",
        "emoji": "🌍",
        "tagline": "Countries, landmarks, oceans & history",
        "color": "#f97316",
    },
    {
        "id": "coding",
        "name": "Tech & Coding",
        "emoji": "💻",
        "tagline": "Robots, games, internet & AI wonders",
        "color": "#2563eb",
    },
    {
        "id": "stories",
        "name": "Stories & Arts",
        "emoji": "🎨",
        "tagline": "Books, music, colors, myths & creativity",
        "color": "#e11d48",
    },
]

BADGE_CATALOG = [
    {"id": "first_quest", "name": "First Quest!", "emoji": "🌟", "desc": "Complete your very first quiz adventure"},
    {"id": "perfect_score", "name": "Golden Crown", "emoji": "👑", "desc": "Score 100% on a quiz of 5+ questions"},
    {"id": "streak_5", "name": "Fire Streak", "emoji": "🔥", "desc": "Hit a 5-answer combo streak in one game"},
    {"id": "streak_10", "name": "Unstoppable!", "emoji": "⚡", "desc": "Hit an epic 10-answer combo streak"},
    {"id": "blitz_hero", "name": "Speed Sprinter", "emoji": "⏱️", "desc": "Score 6+ right in 60-Second Blitz mode"},
    {"id": "survivor", "name": "Heart Guardian", "emoji": "🛡️", "desc": "Answer 8+ questions in 3-Heart Survival"},
    {"id": "daily_star", "name": "Daily Solver", "emoji": "📅", "desc": "Complete today's Daily Brain Teaser"},
    {"id": "quiz_maker", "name": "Quiz Architect", "emoji": "🛠️", "desc": "Create and publish your own quiz question"},
    {"id": "veteran_5", "name": "World Traveler", "emoji": "🧭", "desc": "Play 5 total quiz adventures"},
]


LEGACY_ENRICHMENTS = {
    "What is the capital of France?": ("world", "9-12", "easy", "Home to the sparkling Eiffel Tower!", "Paris is nicknamed 'The City of Light' because it was one of the first European cities to adopt street lighting!"),
    "Which planet is known as the Red Planet?": ("space", "5-8", "easy", "It's named after the Roman god of war and looks rusty orange!", "Mars looks red because its soil is covered in iron oxide — the exact same stuff as rust!"),
    "What is 2 + 2?": ("math", "5-8", "easy", "Count two fingers on your left hand and two on your right!", "Even honeybees can count up to four landmarks when flying to find flowers!"),
    "Who wrote 'Hamlet'?": ("stories", "13-16", "medium", "He is England's most famous playwright from Stratford-upon-Avon.", "William Shakespeare invented over 1,700 everyday English words, including 'eyeball' and 'lonely'!"),
    "What gas do plants absorb from the atmosphere?": ("science", "9-12", "medium", "Humans breathe this gas out, and trees love to take it in!", "Through photosynthesis, a single mature tree can absorb nearly 22 kilograms of carbon dioxide every year!"),
    "Which is the largest ocean on Earth?": ("world", "9-12", "easy", "It sits between Asia, Australia, and the Americas.", "The Pacific Ocean is so gigantic that all of Earth's continents could fit inside it with room to spare!"),
    "Who painted the Mona Lisa?": ("stories", "9-12", "medium", "This Italian Renaissance genius also sketched flying machines!", "Leonardo da Vinci painted the Mona Lisa on a wooden poplar panel, and she has no visible eyebrows!"),
    "Which organ pumps blood through the body?": ("science", "5-8", "easy", "Put your hand on your chest to feel it go lub-dub!", "Your heart beats about 100,000 times every single day to keep blood zooming through your body!"),
    "What is the boiling point of water (°C)?": ("science", "9-12", "easy", "It's a nice round three-digit number at sea level!", "On top of Mount Everest, lower air pressure makes water boil at just 68°C instead of 100°C!"),
    "In which continent is Egypt located?": ("world", "9-12", "easy", "It sits in the northeast corner of the continent with the Sahara Desert.", "The Nile River in Egypt and East Africa is over 6,600 kilometers long!"),
}


CURATED_QUESTIONS = [
    # ================= ANIMALS & NATURE =================
    # 5-8
    ("Which animal is the tallest on land?", "Elephant", "Giraffe", "Lion", "Zebra", "B", "animals", "5-8", "easy", "It has a super long neck to munch leaves at the tops of trees!", "A giraffe's tongue is purplish-blue to protect it from getting sunburned while eating leaves!"),
    ("What do caterpillars turn into?", "Frogs", "Butterflies", "Ladybugs", "Birds", "B", "animals", "5-8", "easy", "They wrap up in a cozy chrysalis and grow colorful wings!", "Butterflies taste their food using tiny sensors on their feet!"),
    ("Which sea creature has eight arms?", "Shark", "Dolphin", "Octopus", "Starfish", "C", "animals", "5-8", "easy", "Think of 'octo' — like an octagon with 8 sides!", "Octopuses have three hearts and blue blood!"),
    ("What food do giant pandas love to eat almost all day?", "Bananas", "Bamboo", "Acorn nuts", "Carrots", "B", "animals", "5-8", "easy", "It's a tall, crunchy green plant that grows in forests!", "Giant pandas spend up to 12 hours a day munching bamboo!"),
    # 9-12
    ("Which bird is the only one that can fly backward?", "Eagle", "Hummingbird", "Penguin", "Owl", "B", "animals", "9-12", "medium", "Its tiny wings beat up to 80 times per second!", "Hummingbirds flap their wings in a figure-eight pattern, letting them hover and fly backward like helicopters!"),
    ("Which mammal is truly capable of sustained flight?", "Flying Squirrel", "Bat", "Ostrich", "Sugar Glider", "B", "animals", "9-12", "medium", "Flying squirrels only glide — this nocturnal mammal flaps real wings!", "Bats make up about one-fifth of all mammal species on Earth!"),
    ("How do dolphins find fish in dark or murky water?", "Night-vision goggles", "Echolocation", "Glowing fins", "Smelling underwater", "B", "animals", "9-12", "medium", "They send out clicks and listen to the bouncing echoes!", "Dolphins can tell the size, shape, and even speed of an object just from sound echoes!"),
    ("Which is the fastest land animal in short sprints?", "Pronghorn", "Cheetah", "Greyhound", "Ostrich", "B", "animals", "9-12", "easy", "This spotted big cat can accelerate faster than many sports cars!", "A cheetah can go from 0 to 96 km/h (60 mph) in just 3 seconds!"),
    # 13-16
    ("Which extremophile microscopic creature can survive the vacuum of outer space?", "Amoeba", "Tardigrade", "Paramecium", "Euglena", "B", "animals", "13-16", "hard", "Also affectionately called a 'water bear' or 'moss piglet'!", "Tardigrades enter a state called cryptobiosis, losing 99% of their water to survive extreme radiation and space!"),
    ("What is the symbiotic partnership between fungi and plant roots called?", "Parasitism", "Mycorrhiza", "Commensalism", "Osmosis", "B", "animals", "13-16", "hard", "Often nicknamed the 'Wood Wide Web' in forest ecology!", "Through mycorrhizal networks, trees in a forest can actually share nutrients and chemical warning signals!"),
    ("Which mammal lays eggs instead of giving birth to live young?", "Koala", "Platypus", "Wombat", "Opossum", "B", "animals", "13-16", "medium", "This duck-billed Australian mammal is a monotreme!", "Platypuses don't have stomachs — their gullet connects straight to their intestines, and they sense electric fields in water!"),
    ("Why are flamingos pink?", "Genetic feather ink", "Carotenoid pigments in their diet", "Sunlight reflection", "Warm mineral mud", "B", "animals", "13-16", "medium", "You are what you eat — especially brine shrimp and blue-green algae!", "Baby flamingos hatch with grey-white feathers and only turn pink after eating algae and shrimp rich in carotenoids!"),

    # ================= SPACE & STARS =================
    # 5-8
    ("What gives Earth warm light during the daytime?", "The Moon", "The Sun", "Mars", "Comets", "B", "space", "5-8", "easy", "It's the big bright star at the center of our solar system!", "The Sun is so huge that over one million Earths could fit inside it!"),
    ("Who travels in a rocket ship to explore outer space?", "Firefighter", "Astronaut", "Submarine Captain", "Chef", "B", "space", "5-8", "easy", "'Astro' means star and 'naut' means sailor — a star sailor!", "In space, astronauts grow up to 5 cm taller temporarily because microgravity lets their spines stretch out!"),
    ("Which planet is famous for its big, shiny rings?", "Mercury", "Saturn", "Venus", "Mars", "B", "space", "5-8", "easy", "Its rings are made of billions of sparkling ice and rock chunks!", "Saturn is mostly made of gas and is so light for its size that it could float in a giant cosmic bathtub!"),
    ("What do we see shining in the night sky that reflects sunlight?", "Rainbows", "The Moon", "Clouds", "Tornadoes", "B", "space", "5-8", "easy", "Sometimes it looks like a full circle and sometimes like a banana crescent!", "Footprints left by astronauts on the Moon stay there for millions of years because the Moon has no wind!"),
    # 9-12
    ("Which is the largest planet in our Solar System?", "Saturn", "Jupiter", "Neptune", "Uranus", "B", "space", "9-12", "easy", "It has a giant storm called the Great Red Spot!", "Jupiter's Great Red Spot is a spinning storm bigger than the entire planet Earth!"),
    ("What is the name of the galaxy we live in?", "Andromeda", "The Milky Way", "Whirlpool Galaxy", "Sombrero Galaxy", "B", "space", "9-12", "easy", "It sounds like a creamy, starry river across the night sky!", "Our Milky Way galaxy holds between 100 billion and 400 billion stars!"),
    ("Which planet is closest to the Sun?", "Venus", "Mercury", "Mars", "Earth", "B", "space", "9-12", "medium", "Named after the swift Roman messenger god!", "Even though Mercury is closest to the Sun, Venus is actually hotter because of its thick heat-trapping atmosphere!"),
    ("What force keeps the planets orbiting around the Sun?", "Magnetism", "Gravity", "Friction", "Solar Wind", "B", "space", "9-12", "easy", "It's the same invisible pull that brings a tossed ball back to the ground!", "Without the Sun's gravity, Earth would zoom off into deep space in a straight line!"),
    # 13-16
    ("What is the boundary around a black hole beyond which not even light can escape?", "Singularity", "Event Horizon", "Accretion Disk", "Photon Sphere", "B", "space", "13-16", "medium", "Once anything crosses this 'horizon', no event inside can ever be seen outside!", "Near a black hole's event horizon, gravity is so intense that time itself ticks slower compared to observers far away!"),
    ("Approximately how long does light from the Sun take to reach Earth?", "8 seconds", "8 minutes and 20 seconds", "2 hours", "1 light-year", "B", "space", "13-16", "medium", "Light travels ~300,000 km/s across 150 million km!", "Whenever you look at the Sun safely through a solar filter, you're actually seeing how it looked over 8 minutes ago!"),
    ("Which space telescope launched on December 25, 2021 peers deep into infrared light?", "Hubble", "James Webb Space Telescope", "Kepler", "Chandra", "B", "space", "13-16", "medium", "It has 18 gold-coated hexagonal mirror segments!", "The James Webb Space Telescope orbits 1.5 million km away at Lagrange Point L2 and uses a tennis-court-sized sunshield!"),
    ("What happens to a massive star (10+ solar masses) when its core runs out of fuel?", "Turns into a brown dwarf", "Explodes as a supernova", "Freezes into a comet", "Evaporates quietly", "B", "space", "13-16", "hard", "This titanic stellar explosion can briefly outshine an entire galaxy!", "The iron in your blood and the gold in jewelry were forged inside ancient stars and supernovae!"),

    # ================= SCIENCE LAB =================
    # 5-8
    ("What happens to liquid water when it gets super cold in the freezer?", "Turns into steam", "Turns into ice", "Turns into sand", "Disappears", "B", "science", "5-8", "easy", "You put cubes of it into cold juice on a hot summer day!", "Water expands slightly when it freezes, which is why ice cubes float on top of water!"),
    ("Which sense do you use your ears for?", "Smelling", "Hearing", "Tasting", "Seeing", "B", "science", "5-8", "easy", "Music, birds chirping, and laughter all travel as sound waves!", "The three tiniest bones in your entire body are tucked right inside your middle ear!"),
    ("What color do you get when you mix yellow and blue paint?", "Purple", "Green", "Orange", "Pink", "B", "science", "5-8", "easy", "It's the color of fresh grass and tree leaves!", "Your eyes can distinguish millions of different shades, and humans actually see more shades of green than any other color!"),
    ("Which object will a magnet stick to?", "Wooden spoon", "Iron paperclip", "Rubber duck", "Glass marble", "B", "science", "5-8", "easy", "Magnets love metals like iron, nickel, and steel!", "Earth itself acts like a giant bar magnet because of swirling liquid iron deep in its outer core!"),
    # 9-12
    ("What is the chemical symbol for water?", "CO2", "H2O", "O2", "NaCl", "B", "science", "9-12", "easy", "Two hydrogen atoms holding hands with one oxygen atom!", "Every drop of water on Earth has been recycled through clouds, oceans, and even dinosaurs for billions of years!"),
    ("Which part of a cell holds the DNA instructions and acts like its control center?", "Cell wall", "Nucleus", "Ribosome", "Vacuole", "B", "science", "9-12", "medium", "It shares its name with the center of an atom!", "If you uncoiled all the DNA inside just ONE human cell, it would stretch about 2 meters long!"),
    ("Why does a rainbow appear when sunlight shines through raindrops?", "Clouds paint the sky", "Light bends and splits into colors", "Wind mixes dust", "Lightning charges air", "B", "science", "9-12", "medium", "Each raindrop acts like a tiny glass prism refracting light!", "From an airplane high in the sky, a complete rainbow actually looks like a full circle!"),
    ("Which state of matter are lightning bolts and glowing neon signs made of?", "Liquid", "Plasma", "Solid", "Gel", "B", "science", "9-12", "hard", "It's the super-energized fourth state of matter — stars are made of it too!", "Over 99% of the visible universe (stars and nebulae) is in the plasma state!"),
    # 13-16
    ("According to Newton's Third Law, for every action there is...", "Greater momentum", "An equal and opposite reaction", "Zero net energy", "Constant acceleration", "B", "science", "13-16", "medium", "This is how rockets push exhaust downward to blast upward!", "Even in empty space with no air to push against, rockets accelerate by hurling exhaust mass backward!"),
    ("What is the powerhouse organelle of eukaryotic cells that generates ATP?", "Golgi apparatus", "Mitochondria", "Lysosome", "Endoplasmic reticulum", "B", "science", "13-16", "easy", "Probably the most famous sentence in biology class!", "Mitochondria have their very own circular DNA, hinting they were once free-living ancient bacteria!"),
    ("Which element has atomic number 6 and forms the backbone of all known life?", "Nitrogen", "Carbon", "Silicon", "Oxygen", "B", "science", "13-16", "medium", "Both pencil graphite and sparkling diamonds are pure forms of it!", "Because carbon has 4 valence electrons, it can bond into rings, chains, and complex molecules like proteins and DNA!"),
    ("What does a pH value of 3 indicate about a solution?", "Strongly basic", "Acidic", "Perfectly neutral", "Supersaturated", "B", "science", "13-16", "medium", "Pure water is pH 7; lemon juice and vinegar sit around pH 2–3!", "The pH scale is logarithmic, meaning pH 3 is ten times more acidic than pH 4 and 10,000 times more acidic than pure water!"),

    # ================= MATH & LOGIC =================
    # 5-8
    ("How many sides does a triangle have?", "2", "3", "4", "5", "B", "math", "5-8", "easy", "Think of a tricycle — 'tri' means three!", "Triangles are the strongest shape in building bridges because their angles stay rigid under pressure!"),
    ("If you have 5 apples and a friend gives you 3 more, how many apples do you have?", "7", "8", "9", "6", "B", "math", "5-8", "easy", "Start at 5 and count up three steps: 6, 7, ...!", "Apple seeds grow inside a five-pointed star pattern if you slice an apple sideways across the middle!"),
    ("Which number comes right after 19?", "18", "20", "21", "29", "B", "math", "5-8", "easy", "Two groups of ten!", "In Mayan numerals, 20 was the base of their counting system because humans have 10 fingers and 10 toes!"),
    ("Which shape is round like a basketball with zero corners?", "Square", "Circle", "Rectangle", "Star", "B", "math", "5-8", "easy", "Wheels use this shape so bicycles roll smoothly!", "Every point on the edge of a circle is the exact same distance from its center!"),
    # 9-12
    ("What is 9 × 7?", "56", "63", "72", "54", "B", "math", "9-12", "medium", "Finger trick: 7 × 10 is 70, now subtract one 7!", "Notice a neat pattern with 9s: 6 + 3 = 9! Every multiple of 9 up to 90 has digits that add up to 9!"),
    ("How many degrees are the interior angles of any triangle altogether?", "90°", "180°", "270°", "360°", "B", "math", "9-12", "medium", "Half of a full 360° spin!", "If you tear off the three corners of any paper triangle and line them up point-to-point, they always form a flat straight line!"),
    ("What comes next in the pattern: 2, 4, 8, 16, ___?", "20", "32", "24", "64", "B", "math", "9-12", "medium", "Each number doubles the one before it!", "Powers of 2 are how computers count in binary — 2, 4, 8, 16, 32, 64, 128, 256!"),
    ("A pizza is cut into 8 equal slices and you eat 2 slices. What simplified fraction did you eat?", "1/2", "1/4", "1/3", "2/4", "B", "math", "9-12", "medium", "2 out of 8 simplifies when you divide top and bottom by 2!", "Two slices out of eight is one-quarter (25%) of the whole pizza!"),
    # 13-16
    ("In a right-angled triangle with legs of length 3 and 4, what is the hypotenuse?", "6", "5", "7", "25", "B", "math", "13-16", "medium", "Use Pythagoras: a² + b² = c² (9 + 16 = 25)!", "Ancient Egyptian builders used knotted ropes with 3-4-5 spacing to lay out perfect 90-degree corners!"),
    ("If 3x + 7 = 22, what is the value of x?", "4", "5", "6", "3", "B", "math", "13-16", "easy", "Subtract 7 from both sides first, then divide by 3!", "The word 'algebra' comes from 'al-jabr' in a 9th-century book by Persian mathematician Al-Khwarizmi!"),
    ("What is the probability of rolling an even number on a fair 6-sided die?", "1/6", "1/2", "1/3", "2/3", "B", "math", "13-16", "easy", "Count how many faces out of {1, 2, 3, 4, 5, 6} are even!", "Opposite faces on a standard 6-sided die always add up to 7 (1&6, 2&5, 3&4)!"),
    ("What is the next prime number after 13?", "15", "17", "19", "14", "B", "math", "13-16", "medium", "Remember 15 is 3 × 5, so check the next odd number!", "Prime numbers are the building blocks of modern internet encryption that keeps messages private!"),

    # ================= WORLD EXPLORER =================
    # 5-8
    ("Which frozen continent at the bottom of the globe is home to Emperor penguins?", "Africa", "Antarctica", "Europe", "Australia", "B", "world", "5-8", "easy", "It's covered in thick ice around the South Pole!", "Polar bears live in the Arctic north, while wild penguins live in the Southern Hemisphere like Antarctica!"),
    ("Where were the famous giant stone Pyramids of Giza built?", "Brazil", "Egypt", "Japan", "Canada", "B", "world", "5-8", "easy", "A sunny land of pharaohs and camels along the Nile River!", "The Great Pyramid of Giza was built with over 2 million heavy limestone blocks!"),
    ("What colors are on the national flag of Pakistan?", "Blue and Yellow", "Green and White", "Red and Black", "Orange and Purple", "B", "world", "5-8", "easy", "It features a white crescent moon and a five-pointed star!", "In Pakistan's flag, green represents the Muslim majority and the white stripe represents religious minorities and peace!"),
    ("Which country is shaped like a fancy high-heeled boot on the map?", "India", "Italy", "Mexico", "Norway", "B", "world", "5-8", "easy", "Pizza and pasta were invented there too!", "Italy has more UNESCO World Heritage sites than any other country in the world!"),
    # 9-12
    ("Which is the highest mountain peak above sea level on Earth?", "K2", "Mount Everest", "Kilimanjaro", "Mont Blanc", "B", "world", "9-12", "easy", "Located in the Himalayas on the border of Nepal and Tibet!", "Mount Everest is 8,848.86 meters tall — and tectonic plates push it a tiny fraction higher every year!"),
    ("Which country is known as 'The Land of the Rising Sun'?", "Thailand", "Japan", "South Korea", "New Zealand", "B", "world", "9-12", "easy", "Its flag shows a bright red sun disc on a white background!", "Japan is an island archipelago made up of over 14,000 islands, though most people live on four main ones!"),
    ("Which magnificent mountain peak — the 2nd highest on Earth — is located in Pakistan's Karakoram range?", "Nanga Parbat", "K2", "Matterhorn", "Fuji", "B", "world", "9-12", "medium", "Its short code name starts with 'K' for Karakoram!", "At 8,611 meters (28,251 ft), K2 in Gilgit-Baltistan is famous among mountaineers worldwide!"),
    ("Which river carries the largest volume of water in the world?", "Danube", "Amazon River", "Thames", "Mississippi", "B", "world", "9-12", "medium", "It winds through South America's giant tropical rainforest!", "The Amazon River pours roughly 209,000 cubic meters of fresh water into the Atlantic Ocean every single second!"),
    # 13-16
    ("Which ancient trade network connected East Asia with the Mediterranean and South Asia for centuries?", "Amber Road", "The Silk Road", "Incense Route", "Trans-Saharan Trail", "B", "world", "13-16", "medium", "Named after a luxurious fabric prized from ancient China!", "Along with silk and spices, the Silk Road carried paper-making, astronomy, mathematics, and languages across continents!"),
    ("Which strait separates Europe (Spain) from Africa (Morocco) by only about 14 km?", "Bering Strait", "Strait of Gibraltar", "Strait of Hormuz", "Strait of Malacca", "B", "world", "13-16", "medium", "It links the Atlantic Ocean directly to the Mediterranean Sea!", "On a clear day, you can stand on the coast of southern Spain and see the mountains of Morocco across the water!"),
    ("Which Bronze Age civilization built remarkably planned cities like Mohenjo-daro and Harappa?", "Mesopotamian", "Indus Valley Civilization", "Minoan", "Inca", "B", "world", "13-16", "medium", "Flourished along the Indus River basin over 4,500 years ago!", "Mohenjo-daro featured grid-pattern streets, brick homes with indoor plumbing, and the famous Great Bath!"),
    ("Which imaginary line at 0° longitude runs through Greenwich, London?", "Equator", "Prime Meridian", "Tropic of Cancer", "International Date Line", "B", "world", "13-16", "medium", "World time zones (UTC/GMT) are measured east and west from it!", "Stand astraddle the Prime Meridian line in Greenwich and you have one foot in the Eastern Hemisphere and one in the Western!"),

    # ================= TECH & CODING =================
    # 5-8
    ("Which part of a computer lets you point and click on icons?", "Speaker", "Mouse", "Printer", "Microphone", "B", "coding", "5-8", "easy", "It's named after a tiny squeaky animal with a tail!", "The very first computer mouse invented in the 1960s was carved out of a block of wood!"),
    ("What do we call a step-by-step list of instructions that tells a robot what to do?", "A sandwich", "Code (or Algorithm)", "A pillow", "A shadow", "B", "coding", "5-8", "easy", "Just like a recipe tells a baker what step comes next!", "Even brushing your teeth follows an algorithm: wet brush, add toothpaste, brush for 2 minutes, rinse!"),
    ("If there is a mistake in a computer program, what funny insect name do coders call it?", "Wormy", "A Bug", "A Butterfly", "A Snail", "B", "coding", "5-8", "easy", "Fixing mistakes in code is called 'debugging'!", "In 1947, engineers found a real moth stuck inside a giant relay computer and taped it into their logbook as the 'first actual case of bug being found'!"),
    ("Which key on a keyboard puts a gap between words when you type?", "Escape", "Spacebar", "Caps Lock", "Shift", "B", "coding", "5-8", "easy", "It's the widest bar at the very bottom of the keyboard!", "Typists tap the spacebar millions of times a year — that's why both thumbs can reach it easily!"),
    # 9-12
    ("In coding, what structure repeats a block of instructions multiple times?", "A Variable", "A Loop", "A Comment", "A Pixel", "B", "coding", "9-12", "easy", "Think of a roller coaster going round and round!", "Instead of copying the same line of code 1,000 times, programmers write a 2-line loop!"),
    ("Which two digits make up the binary language inside every computer chip?", "1 and 2", "0 and 1", "A and B", "5 and 9", "B", "coding", "9-12", "easy", "Tiny switches inside chips are either OFF or ON!", "Every photo, song, and video game on a computer is ultimately stored as billions of 0s and 1s called bits!"),
    ("What does HTML stand for when building websites?", "High Tech Machine Logic", "HyperText Markup Language", "Home Tool Maker Line", "Hyperlink Text Mode List", "B", "coding", "9-12", "medium", "HTML builds the skeleton of web pages, while CSS adds colors and style!", "Tim Berners-Lee invented HTML in 1990 so scientists around the world could easily share linked documents!"),
    ("In Scratch or Python, what do we call a named box that stores changing info like `score = 10`?", "A Loop", "A Variable", "A Monitor", "A Firewall", "B", "coding", "9-12", "easy", "Its value can 'vary' as you earn more points in a game!", "Good variable names like `player_hearts` make code super easy for teammates to read!"),
    # 13-16
    ("In Python, what will `len(['fox', 'owl', 'bear'])` return?", "11", "3", "2", "4", "B", "coding", "13-16", "easy", "`len()` counts how many items are inside the list!", "Python was named by Guido van Rossum after the comedy troupe 'Monty Python', not the snake!"),
    ("Which data structure follows the LIFO (Last-In, First-Out) principle, like an 'Undo' history?", "Queue", "Stack", "Hash Table", "Binary Tree", "B", "coding", "13-16", "medium", "Picture a stack of pancakes — you take the top one off first!", "Every time you press Ctrl+Z to Undo, your app pops the most recent action off a Stack!"),
    ("What does HTTP status code `404` mean when browsing the web?", "Server Overloaded", "Not Found", "Unauthorized", "Success OK", "B", "coding", "13-16", "easy", "You see it when a link points to a page that doesn't exist!", "`200` means OK, `301` means Moved Permanently, `404` means Not Found, and `500` means Internal Server Error!"),
    ("What is the time complexity of Binary Search on a sorted array of `n` elements?", "O(n)", "O(log n)", "O(n²)", "O(1)", "B", "coding", "13-16", "hard", "Each comparison cuts the remaining search space in half!", "With binary search, finding 1 item among 1,000,000 sorted items takes at most 20 checks!"),

    # ================= STORIES & ARTS =================
    # 5-8
    ("In the fairy tale, what did Cinderella accidentally leave behind on the palace stairs?", "A golden hat", "A glass slipper", "A magic umbrella", "A silver spoon", "B", "stories", "5-8", "easy", "She wore a matching pair on her feet to the royal ball!", "Versions of the Cinderella story have been told in cultures from ancient Egypt and China to Europe!"),
    ("How many strings does a standard acoustic guitar have?", "4", "6", "8", "10", "B", "stories", "5-8", "easy", "Two more strings than a 4-string ukulele!", "From thickest to thinnest, standard guitar strings are tuned E-A-D-G-B-E!"),
    ("Which wooden puppet's nose grew longer whenever he told a fib?", "Peter Pan", "Pinocchio", "Aladdin", "Robin Hood", "B", "stories", "5-8", "easy", "Carved by a kindly woodcarver named Geppetto!", "Pinocchio was written by Italian author Carlo Collodi in 1883!"),
    ("Which three colors are the Primary Colors in traditional painting?", "Green, Orange, Purple", "Red, Yellow, Blue", "Pink, Brown, Grey", "Black, White, Gold", "B", "stories", "5-8", "easy", "You can mix these three together to create almost all other paint colors!", "Mixing two primary colors gives secondary colors: Orange, Green, and Purple!"),
    # 9-12
    ("At Hogwarts in Harry Potter, what sport do wizards play flying on broomsticks?", "Skyball", "Quidditch", "Broom Polo", "Wizard Tag", "B", "stories", "9-12", "easy", "Seekers try to catch the tiny winged Golden Snitch worth 150 points!", "Real-life college students even adapted a ground version called Quadball played across dozens of countries!"),
    ("Which famous composer continued writing masterpieces like his 9th Symphony even after losing his hearing?", "Mozart", "Ludwig van Beethoven", "Bach", "Chopin", "B", "stories", "9-12", "medium", "He felt the vibrations of his piano keys to hear the notes in his mind!", "Beethoven sawed the legs off one of his pianos so he could feel its vibrations through the wooden floor!"),
    ("In Greek mythology, which winged horse sprang forth and flew among the clouds?", "Centaur", "Pegasus", "Griffin", "Phoenix", "B", "stories", "9-12", "easy", "There is even a starry autumn constellation named after this flying steed!", "Legend says wherever Pegasus struck his hoof on Mount Helicon, a poetic spring of water bubbled up!"),
    ("What Japanese art form transforms a single flat sheet of paper into cranes, frogs, and dragons without scissors?", "Calligraphy", "Origami", "Bonsai", "Mosaic", "B", "stories", "9-12", "easy", "'Ori' means folding and 'kami' means paper!", "NASA engineers use origami folding patterns to pack giant solar panels neatly inside narrow rocket cones!"),
    # 13-16
    ("Who painted 'The Starry Night' featuring swirling cobalt skies and a glowing crescent moon?", "Claude Monet", "Vincent van Gogh", "Salvador Dalí", "Pablo Picasso", "B", "stories", "13-16", "easy", "This Dutch Post-Impressionist painted it in 1889!", "Physicists studying 'The Starry Night' discovered its swirling brushstrokes closely match real mathematical equations of fluid turbulence!"),
    ("Which literary device gives human qualities to non-human things, like 'the wind whispered through the pines'?", "Alliteration", "Personification", "Hyperbole", "Oxymoron", "B", "stories", "13-16", "easy", "Look for the root word 'person' inside the answer!", "Writers use personification to make landscapes, weather, and objects feel vivid and emotionally alive!"),
    ("In J.R.R. Tolkien's 'The Hobbit', what is the name of the dragon guarding the treasure under Lonely Mountain?", "Fafnir", "Smaug", "Glaurung", "Alduin", "B", "stories", "13-16", "medium", "Bilbo Baggins converses with him in riddles inside Erebor!", "Tolkien was a linguistics professor who invented entire working Elvish languages before writing his Middle-earth novels!"),
    ("In music notation, what does the Italian dynamic marking 'crescendo' instruct musicians to do?", "Play much faster", "Gradually get louder", "Stop abruptly", "Pluck the strings", "B", "stories", "13-16", "medium", "Its opposite — gradually getting softer — is 'decrescendo' or 'diminuendo'!", "Italian became the international language of sheet music during the Renaissance and Baroque eras!"),
]


STARTER_HALL_OF_FAME = [
    ("Zara_Star", "🦄", "5-8", "animals", "classic", 5, 5, 160, 5, 42),
    ("LeoRocket", "🚀", "5-8", "space", "classic", 4, 5, 115, 4, 55),
    ("Ayan_Coder", "🤖", "9-12", "coding", "classic", 10, 10, 340, 10, 74),
    ("MayaQuest", "🦊", "9-12", "science", "blitz", 9, 10, 295, 7, 58),
    ("Hamza_Pro", "⚡", "13-16", "mix", "classic", 10, 10, 380, 10, 61),
    ("Sara_Nova", "🦉", "13-16", "space", "survival", 11, 12, 360, 9, 88),
]


def _ensure_column(db: Session, table: str, column: str, col_def: str):
    rows = db.execute(text(f"PRAGMA table_info({table})")).fetchall()
    existing = {r[1] for r in rows}
    if column not in existing:
        db.execute(text(f"ALTER TABLE {table} ADD COLUMN {column} {col_def}"))
        db.commit()


def ensure_schema_and_seed(db: Session):
    """Safely upgrades legacy SQLite tables and seeds age-grouped questions + starter leaderboard."""
    # Upgrade users table
    _ensure_column(db, "users", "avatar", "VARCHAR DEFAULT '🦊'")
    _ensure_column(db, "users", "age_group", "VARCHAR DEFAULT '9-12'")
    _ensure_column(db, "users", "xp", "INTEGER DEFAULT 0")
    _ensure_column(db, "users", "coins", "INTEGER DEFAULT 50")
    _ensure_column(db, "users", "best_streak", "INTEGER DEFAULT 0")
    _ensure_column(db, "users", "games_played", "INTEGER DEFAULT 0")
    _ensure_column(db, "users", "badges", "VARCHAR DEFAULT '[]'")
    _ensure_column(db, "users", "created_at", "DATETIME")

    # Upgrade questions table
    _ensure_column(db, "questions", "category", "VARCHAR DEFAULT 'world'")
    _ensure_column(db, "questions", "age_group", "VARCHAR DEFAULT '9-12'")
    _ensure_column(db, "questions", "difficulty", "VARCHAR DEFAULT 'medium'")
    _ensure_column(db, "questions", "hint", "VARCHAR DEFAULT 'Look closely at all four options!'")
    _ensure_column(db, "questions", "fun_fact", "VARCHAR DEFAULT 'Every question grows your curiosity!'")
    _ensure_column(db, "questions", "author", "VARCHAR DEFAULT 'QuizQuest'")

    # Upgrade results table
    _ensure_column(db, "results", "player_name", "VARCHAR DEFAULT 'Explorer'")
    _ensure_column(db, "results", "player_avatar", "VARCHAR DEFAULT '🦊'")
    _ensure_column(db, "results", "age_group", "VARCHAR DEFAULT '9-12'")
    _ensure_column(db, "results", "category", "VARCHAR DEFAULT 'mix'")
    _ensure_column(db, "results", "mode", "VARCHAR DEFAULT 'classic'")
    _ensure_column(db, "results", "xp_earned", "INTEGER DEFAULT 0")
    _ensure_column(db, "results", "max_streak", "INTEGER DEFAULT 0")
    _ensure_column(db, "results", "time_taken_sec", "INTEGER DEFAULT 0")
    _ensure_column(db, "results", "created_at", "DATETIME")

    # Enrich existing legacy questions if present
    existing_questions = db.query(Question).all()
    existing_texts = set()
    for q in existing_questions:
        existing_texts.add((q.question_text or "").strip())
        meta = LEGACY_ENRICHMENTS.get((q.question_text or "").strip())
        if meta:
            cat, age, diff, hint, fact = meta
            q.category = cat
            q.age_group = age
            q.difficulty = diff
            q.hint = hint
            q.fun_fact = fact
            q.author = "QuizQuest"

    # Insert curated questions that aren't already in DB
    added = 0
    for (q_text, a, b, c, d, corr, cat, age, diff, hint, fact) in CURATED_QUESTIONS:
        if q_text not in existing_texts:
            # Shuffle option slot deterministically based on question text so correct answers aren't always 'B'!
            opts = [a, b, c, d]
            idx_map = {"A": 0, "B": 1, "C": 2, "D": 3}
            correct_val = opts[idx_map[corr]]
            shift = sum(ord(ch) for ch in q_text) % 4
            rotated = opts[shift:] + opts[:shift]
            new_letter = ["A", "B", "C", "D"][rotated.index(correct_val)]

            db.add(
                Question(
                    question_text=q_text,
                    option_a=rotated[0],
                    option_b=rotated[1],
                    option_c=rotated[2],
                    option_d=rotated[3],
                    correct_answer=new_letter,
                    category=cat,
                    age_group=age,
                    difficulty=diff,
                    hint=hint,
                    fun_fact=fact,
                    author="QuizQuest",
                )
            )
            added += 1

    # Seed friendly Hall of Fame entries if none have named players yet
    named_results = (
        db.query(Result)
        .filter(Result.player_name.isnot(None), Result.player_name != "Explorer", Result.xp_earned > 0)
        .count()
    )
    if named_results == 0:
        for pname, pavatar, page, pcat, pmode, pscore, ptotal, pxp, pstreak, ptime in STARTER_HALL_OF_FAME:
            db.add(
                Result(
                    player_name=pname,
                    player_avatar=pavatar,
                    age_group=page,
                    category=pcat,
                    mode=pmode,
                    score=pscore,
                    total_questions=ptotal,
                    xp_earned=pxp,
                    max_streak=pstreak,
                    time_taken_sec=ptime,
                )
            )

    db.commit()
    return added
