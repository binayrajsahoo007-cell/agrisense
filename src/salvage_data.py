"""Rules + data for the Salvage engine. Edit freely; the page reads only from here."""

LOW_MAX = 15      # % damage: sell / trim
MEDIUM_MAX = 40   # % damage: process

# Medium-damage processing options per crop. Yields are rough, for guidance only.
PROCESSING = {
    "Tomato": [
        {"name": "Sun-dried tomatoes", "yield": "about 80-100 g per kg",
         "shelf": "6-12 months in airtight jars (with oil or salt)", "equipment": "Clean trays, sunlight or solar dryer, salt",
         "steps": ["Wash, then cut away every damaged or spotted part", "Halve or slice, sprinkle salt",
                   "Dry on trays in sun or dryer for 2-4 days until leathery", "Cool and store airtight"]},
        {"name": "Tomato puree / ketchup", "yield": "about 400-600 ml puree per kg",
         "shelf": "2-3 days refrigerated; longer if bottled with preservative", "equipment": "Pot, sieve or mixer, clean bottles",
         "steps": ["Wash and cut away all damaged parts", "Boil 10-15 min until soft", "Blend and sieve out skin and seeds",
                   "Cook down; add salt/sugar/vinegar for ketchup", "Fill hot, sterilised bottles and seal"]},
        {"name": "Tomato pickle", "yield": "about 1 kg pickle per kg",
         "shelf": "3-6 months", "equipment": "Jar, oil, salt, spices",
         "steps": ["Cut away damaged parts, dice the rest", "Mix with salt, spices and heated oil", "Store in a clean dry jar"]},
    ],
    "Potato": [
        {"name": "Potato chips / wafers", "yield": "about 200-250 g per kg",
         "shelf": "1-2 months sealed", "equipment": "Slicer, oil, salt",
         "steps": ["Peel deeply and remove any green, sprouted or spotted parts", "Slice thin, rinse starch",
                   "Dry, then fry or sun-dry", "Cool and pack airtight"]},
        {"name": "Potato starch / flour", "yield": "about 100-150 g per kg",
         "shelf": "6+ months dry", "equipment": "Grater, cloth, drying trays",
         "steps": ["Peel and remove all damaged or green portions", "Grate and wash in water, let starch settle",
                   "Pour off water and sun-dry the starch", "Grind and store dry"]},
    ],
    "Chilli": [
        {"name": "Dried chilli / chilli powder", "yield": "about 150-250 g dry per kg",
         "shelf": "6-12 months dry", "equipment": "Drying trays or dryer, grinder",
         "steps": ["Discard any spotted, mouldy or soft chillies", "Dry on trays 5-8 days until brittle",
                   "Grind and store airtight"]},
        {"name": "Chilli sauce", "yield": "about 500 ml per kg",
         "shelf": "1-2 months bottled", "equipment": "Pot, mixer, bottles",
         "steps": ["Remove damaged parts", "Boil with salt and vinegar", "Blend, bottle while hot"]},
    ],
    "Apple": [
        {"name": "Apple puree / jam", "yield": "about 700-900 g per kg",
         "shelf": "6-12 months bottled", "equipment": "Pot, sugar, sterilised jars",
         "steps": ["Cut away all bruised, rotten or scabbed parts generously", "Cook with a little water until soft",
                   "Add sugar and cook until set", "Fill hot jars and seal"]},
        {"name": "Dried apple slices", "yield": "about 100-120 g per kg",
         "shelf": "6+ months", "equipment": "Slicer, dryer",
         "steps": ["Remove damaged portions", "Slice and dip in lemon water", "Dry until leathery"]},
    ],
    "Grape": [
        {"name": "Raisins (dried)", "yield": "about 200-250 g per kg",
         "shelf": "6-12 months", "equipment": "Drying rack or shade dryer",
         "steps": ["Discard any mouldy or split berries", "Wash and dip briefly in hot water", "Dry in shade or dryer for 1-2 weeks"]},
        {"name": "Grape juice / jam", "yield": "about 600 ml juice per kg",
         "shelf": "Juice: days refrigerated; jam: months", "equipment": "Pot, strainer, jars",
         "steps": ["Discard mouldy or rotten berries", "Crush and heat gently", "Strain; for jam add sugar and cook down"]},
    ],
}
DEFAULT_PROCESSING = [
    {"name": "Dry or process only the sound portion", "yield": "varies", "shelf": "varies",
     "equipment": "Knife, clean trays",
     "steps": ["Cut away every damaged or spotted part", "Dry, cook or pickle the clean portion", "Store airtight"]},
]

SELL_TIPS = {
    "Tomato": "Sort into grades; sell the clean ones to the local market or street vendors today, and the rest at a discount to processors or juice sellers.",
    "Potato": "Sort out sprouted or green ones; sell the clean ones soon, since they store well if kept dry.",
}
DEFAULT_SELL_TIP = "Sort into grades. Sell the clean produce quickly at the nearest market, and the slightly damaged lot at a discount to local vendors or processors."

# Not for food: waste-to-value options
WASTE_OPTIONS = [
    {"name": "Compost", "steps": ["Chop the produce", "Layer with dry leaves or straw", "Turn every 1-2 weeks; ready in about 6-8 weeks"],
     "note": "If the damage is from a disease, hot-compost it well, or bury or burn it. Do not add it to a cool pile."},
    {"name": "Vermicompost", "steps": ["Mix with cow dung and dry material", "Add earthworms in a shaded bed", "Keep moist; ready in about 45-60 days"],
     "note": "Avoid heavily diseased material or anything with pesticide residue."},
    {"name": "Biogas feed", "steps": ["Mash and mix with cow dung slurry", "Feed gradually into a biogas digester"],
     "note": "Works best in small, steady amounts. Remove plastic or stones first."},
]
