"""
remedies.py - remedy knowledge base for AgriSense (all 38 PlantVillage classes).

Keys in DISEASES match the model's class names EXACTLY (including the odd
spaces / trailing underscore in a few of them). Healthy classes are generated.
"""

DISCLAIMER = (
    "Chemical names are general guidance only. Doses, permitted products and "
    "waiting periods vary by region and crop stage. Always follow the product "
    "label and consult your local agriculture officer / KVK before spraying."
)


def _d(summary, immediate, organic, chemical, prevention, favors="humid"):
    """favors: 'humid' (wet/humid weather), 'hot_dry', or 'vector' (insect-spread)."""
    return {
        "summary": summary,
        "immediate": immediate,
        "organic": organic,
        "chemical": chemical,
        "prevention": prevention,
        "favors": favors,
    }


_BACTERIAL_SPRAY = ["Copper-based bactericide (copper hydroxide / oxychloride)"]
_NO_CURE_VIRUS = ["No chemical cures a plant virus - fungicides will not help"]

DISEASES = {
    # ---------------- APPLE ----------------
    "Apple___Apple_scab": _d(
        "Fungal disease that thrives in cool, wet spring weather; spots on leaves and fruit.",
        ["Rake up and destroy fallen leaves and infected fruit", "Prune to open the canopy for airflow"],
        ["Sulfur or lime-sulfur sprays early in the season", "Copper sprays before bud break"],
        ["Captan, mancozeb or myclobutanil during wet periods (follow label)"],
        ["Clean up leaf litter every autumn", "Plant scab-resistant varieties", "Avoid overhead irrigation"],
    ),
    "Apple___Black_rot": _d(
        "Fungal disease causing leaf spots, fruit rot and bark cankers.",
        ["Prune out cankers and dead wood, then burn or bury it", "Remove mummified fruit from tree and ground"],
        ["Copper-based sprays during early season"],
        ["Captan or thiophanate-methyl from petal fall onward (follow label)"],
        ["Keep trees vigorous (balanced feeding, watering)", "Disinfect pruning tools", "Remove dead wood yearly"],
    ),
    "Apple___Cedar_apple_rust": _d(
        "Fungal disease that alternates between apple and juniper/cedar trees.",
        ["Remove nearby juniper/cedar galls if possible", "Remove heavily spotted leaves"],
        ["Sulfur sprays from pink bud through petal fall"],
        ["Myclobutanil or mancozeb from pink bud to petal fall (follow label)"],
        ["Plant rust-resistant apple varieties", "Keep apples away from cedar/juniper"],
    ),
    # ---------------- CHERRY ----------------
    "Cherry_(including_sour)___Powdery_mildew": _d(
        "Fungal disease with white powdery coating on leaves and shoots.",
        ["Prune and destroy infected shoots", "Thin the canopy to improve airflow"],
        ["Sulfur spray", "Potassium bicarbonate or neem oil spray"],
        ["Myclobutanil or trifloxystrobin (follow label)"],
        ["Avoid excess nitrogen fertilizer", "Water at the base, not on leaves", "Prune for sunlight and airflow"],
    ),
    # ---------------- CORN ----------------
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": _d(
        "Fungal leaf disease that survives on crop residue; favors warm, humid weather.",
        ["Scout fields regularly, especially before tasseling", "Remove badly infected plants in small plots"],
        ["Limited options: rely on rotation and residue management"],
        ["Strobilurin or triazole fungicide (azoxystrobin, propiconazole) if spread is heavy"],
        ["Rotate with a non-host crop", "Plow under crop residue", "Choose resistant hybrids"],
    ),
    "Corn_(maize)___Common_rust_": _d(
        "Fungal disease with brick-red pustules on both leaf surfaces; usually mild in cool weather.",
        ["Monitor spread; most healthy crops tolerate light infection"],
        ["Maintain good plant nutrition so the crop can tolerate it"],
        ["Triazole or strobilurin fungicide only if severe before tasseling (follow label)"],
        ["Plant resistant hybrids", "Plant early so the crop matures before peak rust"],
    ),
    "Corn_(maize)___Northern_Leaf_Blight": _d(
        "Fungal disease with long, cigar-shaped grey-green lesions; favors cool, humid weather.",
        ["Scout fields; check lower leaves first", "Remove severely infected plants in small plots"],
        ["Residue management and rotation are the main non-chemical tools"],
        ["Propiconazole or azoxystrobin around tasseling if infection is heavy (follow label)"],
        ["Use resistant hybrids", "Rotate crops", "Bury or remove infected residue"],
    ),
    # ---------------- GRAPE ----------------
    "Grape___Black_rot": _d(
        "Fungal disease causing brown leaf spots and shriveled black berries.",
        ["Remove mummified berries and infected leaves", "Prune to open the canopy"],
        ["Copper / Bordeaux mixture as a protective spray"],
        ["Myclobutanil, mancozeb or captan from bud break to a few weeks after bloom"],
        ["Strict sanitation (remove mummies each winter)", "Good airflow and sunlight in the canopy"],
    ),
    "Grape___Esca_(Black_Measles)": _d(
        "Wood-decay fungal complex; striped leaves and spotted berries. No cure once established.",
        ["Mark affected vines", "Cut out infected wood in dry weather and burn it", "Disinfect tools between vines"],
        ["Protect pruning wounds with sealant or Trichoderma-based products"],
        ["No curative fungicide exists; wound protectants help prevent new infections"],
        ["Prune late in dormancy in dry weather", "Avoid large pruning wounds", "Use clean planting material"],
    ),
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)": _d(
        "Fungal leaf spot disease; severe cases cause early leaf drop.",
        ["Remove and destroy infected leaves", "Improve canopy airflow"],
        ["Copper / Bordeaux mixture"],
        ["Mancozeb or copper fungicides (follow label)"],
        ["Avoid overhead irrigation", "Keep the canopy open", "Clean up fallen leaves"],
    ),
    # ---------------- ORANGE ----------------
    "Orange___Haunglongbing_(Citrus_greening)": _d(
        "Bacterial disease spread by the Asian citrus psyllid. Incurable; the tree declines over time.",
        ["Report to your local agriculture officer to confirm", "Remove infected trees as advised locally to protect the orchard"],
        ["Balanced nutrition can prolong tree life but does not cure it"],
        ["Control psyllids with a locally approved insecticide (e.g. imidacloprid, as per local guidance)"],
        ["Buy only certified disease-free nursery plants", "Scout for psyllids on new flush", "Control weeds and neighbouring host plants"],
        favors="vector",
    ),
    # ---------------- PEACH ----------------
    "Peach___Bacterial_spot": _d(
        "Bacterial disease causing leaf spots, shot-holes and fruit lesions.",
        ["Prune out badly infected twigs in dry weather", "Avoid working among wet trees"],
        _BACTERIAL_SPRAY,
        ["Copper in dormancy / early season; oxytetracycline where registered (follow label)"],
        ["Plant tolerant varieties", "Avoid overhead irrigation", "Avoid excess nitrogen; use windbreaks"],
    ),
    # ---------------- PEPPER ----------------
    "Pepper,_bell___Bacterial_spot": _d(
        "Bacterial disease causing water-soaked leaf spots and rough fruit lesions; spreads in wet, warm weather.",
        ["Remove and destroy infected plants/leaves", "Do not handle plants when wet"],
        _BACTERIAL_SPRAY,
        ["Copper + mancozeb tank mix for better control (follow label)"],
        ["Use certified or treated seed", "Rotate out of peppers/tomatoes for 2-3 years", "Use drip irrigation"],
    ),
    # ---------------- POTATO ----------------
    "Potato___Early_blight": _d(
        "Fungal disease with dark concentric-ring spots on older leaves; common in warm weather with alternating wet and dry spells.",
        ["Remove infected lower leaves", "Avoid overhead watering late in the day"],
        ["Copper fungicide", "Bacillus subtilis based bio-fungicide"],
        ["Chlorothalonil, mancozeb or azoxystrobin (follow label)"],
        ["Rotate crops (2-3 years)", "Keep plants well fed (nitrogen, potassium)", "Use certified seed tubers"],
    ),
    "Potato___Late_blight": _d(
        "Very fast-spreading disease (the cause of the Irish famine); thrives in cool, wet weather and can destroy a field in days.",
        ["Remove and destroy infected plants; do not compost them", "Stop overhead irrigation", "Hill up soil to protect tubers"],
        ["Copper-based protective sprays (preventive only)"],
        ["Mancozeb or chlorothalonil as protectants; systemic options like metalaxyl or cymoxanil, rotating modes of action"],
        ["Plant certified seed and resistant varieties", "Destroy cull piles and volunteer plants", "Cut vines before harvest if infected"],
    ),
    # ---------------- SQUASH ----------------
    "Squash___Powdery_mildew": _d(
        "Fungal disease with white powdery patches on leaves; spreads in warm days and humid nights.",
        ["Remove heavily infected leaves", "Improve spacing and airflow"],
        ["Potassium bicarbonate, neem oil, sulfur, or diluted milk spray"],
        ["Myclobutanil or azoxystrobin (check the label is approved for cucurbits)"],
        ["Plant resistant varieties", "Give plants full sun and space", "Water at the base"],
    ),
    # ---------------- STRAWBERRY ----------------
    "Strawberry___Leaf_scorch": _d(
        "Fungal disease causing purple-brown spots that merge and scorch leaves.",
        ["Remove infected leaves", "Renovate beds after harvest and clear debris"],
        ["Copper-based fungicide"],
        ["Captan or myclobutanil (follow label)"],
        ["Choose resistant varieties", "Avoid overcrowding and overhead watering", "Replace old, diseased beds"],
    ),
    # ---------------- TOMATO ----------------
    "Tomato___Bacterial_spot": _d(
        "Bacterial disease with small dark leaf spots and rough fruit spots; spreads in warm, wet weather.",
        ["Remove infected plants/leaves", "Do not work among wet plants"],
        _BACTERIAL_SPRAY,
        ["Copper + mancozeb tank mix (follow label)"],
        ["Use certified or treated seed", "Rotate crops for 2-3 years", "Use drip irrigation, avoid splashing"],
    ),
    "Tomato___Early_blight": _d(
        "Fungal disease with dark target-like spots, starting on older leaves.",
        ["Remove infected lower leaves", "Mulch to stop soil splash"],
        ["Copper fungicide", "Bacillus subtilis based bio-fungicide"],
        ["Chlorothalonil, mancozeb or azoxystrobin (follow label)"],
        ["Rotate crops", "Stake and prune for airflow", "Water at the base"],
    ),
    "Tomato___Late_blight": _d(
        "Very fast-spreading disease with greasy grey-brown patches; thrives in cool, wet weather.",
        ["Remove and destroy infected plants; do not compost them", "Stop overhead watering immediately"],
        ["Copper-based protective sprays (preventive only)"],
        ["Mancozeb or chlorothalonil as protectants; systemic options like metalaxyl or cymoxanil, rotating modes of action"],
        ["Use resistant varieties", "Space and stake plants for airflow", "Destroy volunteer plants and debris"],
    ),
    "Tomato___Leaf_Mold": _d(
        "Fungal disease with yellow patches above and olive mold below the leaf; common in humid greenhouses.",
        ["Reduce humidity and improve ventilation", "Remove infected leaves"],
        ["Copper-based spray", "Bacillus-based bio-fungicide"],
        ["Chlorothalonil or mancozeb (follow label)"],
        ["Grow resistant varieties", "Keep leaves dry; water at the base", "Space and prune plants"],
    ),
    "Tomato___Septoria_leaf_spot": _d(
        "Fungal disease with many small round spots with dark borders and grey centers.",
        ["Remove infected lower leaves", "Mulch to stop soil splash"],
        ["Copper fungicide"],
        ["Chlorothalonil or mancozeb (follow label)"],
        ["Rotate crops for 2-3 years", "Stake plants", "Clean up debris after harvest"],
    ),
    "Tomato___Spider_mites Two-spotted_spider_mite": _d(
        "Tiny pests that suck sap, causing stippling and webbing; explode in hot, dry weather.",
        ["Spray a strong stream of water on leaf undersides", "Isolate or remove heavily infested leaves"],
        ["Neem oil or insecticidal soap on leaf undersides", "Release predatory mites"],
        ["Miticides such as abamectin or spiromesifen, rotating products (follow label)"],
        ["Avoid dusty conditions and water stress", "Scout undersides of leaves weekly", "Avoid broad-spectrum insecticides that kill natural predators"],
        favors="hot_dry",
    ),
    "Tomato___Target_Spot": _d(
        "Fungal disease with brown spots with concentric rings on leaves and fruit.",
        ["Remove infected leaves and debris", "Improve airflow by staking and pruning"],
        ["Copper-based fungicide"],
        ["Chlorothalonil or azoxystrobin (follow label)"],
        ["Rotate crops", "Avoid overhead irrigation", "Clear crop debris after harvest"],
    ),
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": _d(
        "Virus spread by whiteflies; leaves curl and yellow, plants are stunted. No cure.",
        ["Remove and destroy infected plants early", "Control whiteflies around the plot"],
        ["Yellow sticky traps", "Neem oil spray", "Reflective mulch and insect-proof nets"],
        _NO_CURE_VIRUS + ["Control the whitefly vector with a locally approved insecticide (e.g. imidacloprid / acetamiprid)"],
        ["Plant resistant or tolerant varieties", "Raise seedlings under insect-proof net", "Remove weeds that host whiteflies"],
        favors="vector",
    ),
    "Tomato___Tomato_mosaic_virus": _d(
        "Virus spread by hands, tools and seed; mottled, distorted leaves. No cure.",
        ["Remove and destroy infected plants", "Wash hands with soap and disinfect tools between plants"],
        ["Strict hygiene is the main control"],
        _NO_CURE_VIRUS,
        ["Use resistant varieties and certified seed", "Do not handle tobacco before touching plants", "Rotate crops and clear plant debris"],
        favors="vector",
    ),
}

# Crops that have a "healthy" class in the model
_HEALTHY_CROPS = [
    "Apple", "Blueberry", "Cherry_(including_sour)", "Corn_(maize)", "Grape",
    "Peach", "Pepper,_bell", "Potato", "Raspberry", "Soybean", "Strawberry", "Tomato",
]

ALL_LABELS = sorted(list(DISEASES) + [f"{c}___healthy" for c in _HEALTHY_CROPS])

SEVERITY_NOTES = {
    "mild": "Early stage: act now to stop it spreading, and re-check every 2-3 days.",
    "moderate": "Start treatment right away and isolate or separate affected plants.",
    "severe": "Heavy infection: remove the worst-affected plants/leaves, treat the rest, and consult your local agriculture officer.",
}


def severity_level(pct):
    if pct is None:
        return None
    if pct < 10:
        return "mild"
    if pct < 30:
        return "moderate"
    return "severe"


def _clean(text):
    text = text.replace("_", " ").strip()
    return text[:1].upper() + text[1:]


def parse_label(label):
    crop, _, cond = label.partition("___")
    return _clean(crop), (_clean(cond) or "Unknown")


def crops_map():
    """{'Tomato': ['Tomato___Bacterial_spot', ...], ...} for dropdowns."""
    out = {}
    for lab in ALL_LABELS:
        out.setdefault(parse_label(lab)[0], []).append(lab)
    return out


def _weather_note(favors, weather):
    if not weather:
        return None
    t, h = weather.get("temp_c"), weather.get("humidity")
    if favors == "humid" and t is not None and h is not None:
        if h >= 80 and 10 <= t <= 30:
            return "Current conditions (humid, mild-to-warm) favour fast spread. Act within 24-48 hours."
        if h < 60:
            return "Air is fairly dry right now, which slows spread. Keep treating, but risk is lower."
    if favors == "hot_dry" and t is not None and h is not None:
        if t >= 30 and h <= 50:
            return "Hot, dry weather favours mite outbreaks. Check leaf undersides daily."
    if favors == "vector" and t is not None and t >= 25:
        return "Warm weather boosts insect-vector activity. Step up pest control and monitoring."
    return None


def get_remedy(label, severity_pct=None, weather=None):
    """
    label        : exact model class name, e.g. 'Tomato___Late_blight'
    severity_pct : affected leaf area % (optional)
    weather      : {'temp_c': float, 'humidity': float} (optional)
    """
    crop, condition = parse_label(label)
    level = severity_level(severity_pct)

    if label.endswith("___healthy"):
        return {
            "crop": crop, "condition": condition, "healthy": True, "level": None,
            "summary": f"Your {crop.lower()} plant looks healthy. No treatment needed.",
            "immediate": [], "organic": [], "chemical": [],
            "prevention": [
                "Keep scouting every few days for early symptoms",
                "Water at the base and avoid wetting leaves",
                "Keep good spacing and airflow",
                "Remove fallen leaves and debris regularly",
            ],
            "severity_note": None, "weather_note": None,
        }

    data = DISEASES.get(label)
    if data is None:  # unknown label: safe generic advice
        return {
            "crop": crop, "condition": condition, "healthy": False, "level": level,
            "summary": "No specific remedy is stored for this condition yet.",
            "immediate": ["Isolate the affected plant", "Remove badly affected leaves"],
            "organic": ["Neem oil spray as a general-purpose option"],
            "chemical": ["Consult your local agriculture officer before using any chemical"],
            "prevention": ["Improve airflow", "Avoid overhead watering", "Keep tools and area clean"],
            "severity_note": SEVERITY_NOTES.get(level), "weather_note": None,
        }

    return {
        "crop": crop, "condition": condition, "healthy": False, "level": level,
        "summary": data["summary"],
        "immediate": list(data["immediate"]),
        "organic": list(data["organic"]),
        "chemical": list(data["chemical"]),
        "prevention": list(data["prevention"]),
        "severity_note": SEVERITY_NOTES.get(level),
        "weather_note": _weather_note(data["favors"], weather),
    }
