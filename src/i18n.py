import json
import os
import re
import threading

import streamlit as st

try:
    from deep_translator import GoogleTranslator
except Exception:
    GoogleTranslator = None

LANGS = {"en": "English", "hi": "हिन्दी", "or": "ଓଡ଼ିଆ"}


def get_lang():
    return st.session_state.get("lang_code", "en")


def language_selector():
    """Call once near the top of EVERY page."""
    if "lang_code" not in st.session_state:
        st.session_state["lang_code"] = "en"
    codes = list(LANGS)
    choice = st.sidebar.selectbox(
        "🌐 Language / भाषा / ଭାଷା",
        codes,
        index=codes.index(st.session_state["lang_code"]),
        format_func=lambda c: LANGS[c],
        key="lang_selector_box",
    )
    if choice != st.session_state["lang_code"]:
        st.session_state["lang_code"] = choice
        st.rerun()


S = {
    # ---------- Home ----------
    "tagline": {
        "en": "Scan a leaf, treat it right, and sell your harvest at the best price.",
        "hi": "पत्ती स्कैन करें, सही इलाज करें और अपनी फसल सबसे अच्छे दाम पर बेचें।",
        "or": "ପତ୍ର ସ୍କାନ୍ କରନ୍ତୁ, ସଠିକ୍ ଉପଚାର କରନ୍ତୁ ଏବଂ ଆପଣଙ୍କ ଫସଲ ସର୍ବୋତ୍ତମ ଦାମରେ ବିକ୍ରି କରନ୍ତୁ।"},
    "humidity": {"en": "Humidity", "hi": "आर्द्रता", "or": "ଆର୍ଦ୍ରତା"},
    "weather_unavail": {
        "en": "Weather unavailable right now",
        "hi": "अभी मौसम की जानकारी उपलब्ध नहीं",
        "or": "ବର୍ତ୍ତମାନ ପାଣିପାଗ ତଥ୍ୟ ଉପଲବ୍ଧ ନାହିଁ"},
    "alert_warn": {
        "en": "⚠️ Warm and very humid today. Fungal diseases like blight spread fast in this weather. Scan your crops and check Weather risk.",
        "hi": "⚠️ आज गर्म और बहुत उमस है। ऐसे मौसम में झुलसा जैसे फफूंद रोग तेज़ी से फैलते हैं। अपनी फसल स्कैन करें और मौसम जोखिम देखें।",
        "or": "⚠️ ଆଜି ଗରମ ଏବଂ ଅତ୍ୟଧିକ ଆର୍ଦ୍ରତା ଅଛି। ଏପରି ପାଣିପାଗରେ ଝଲସା ପରି ଫଙ୍ଗସ୍ ରୋଗ ଶୀଘ୍ର ବ୍ୟାପେ। ଆପଣଙ୍କ ଫସଲ ସ୍କାନ୍ କରନ୍ତୁ ଏବଂ ପାଣିପାଗ ବିପଦ ଦେଖନ୍ତୁ।"},
    "alert_ok": {
        "en": "✅ Weather looks calm for your crops today.",
        "hi": "✅ आज मौसम आपकी फसल के लिए ठीक है।",
        "or": "✅ ଆଜି ପାଣିପାଗ ଆପଣଙ୍କ ଫସଲ ପାଇଁ ଶାନ୍ତ ଅଛି।"},
    "sec_protect": {"en": "Protect your crop", "hi": "अपनी फसल बचाएँ", "or": "ଆପଣଙ୍କ ଫସଲ ସୁରକ୍ଷିତ ରଖନ୍ତୁ"},
    "sec_protect_sub": {
        "en": "Find the problem, learn the cure, and buy what you need.",
        "hi": "समस्या पहचानें, इलाज जानें और ज़रूरी दवा खरीदें।",
        "or": "ସମସ୍ୟା ଚିହ୍ନଟ କରନ୍ତୁ, ଉପଚାର ଜାଣନ୍ତୁ ଏବଂ ଆବଶ୍ୟକ ଔଷଧ କିଣନ୍ତୁ।"},
    "sec_sell": {"en": "Sell your harvest", "hi": "अपनी उपज बेचें", "or": "ଆପଣଙ୍କ ଫସଲ ବିକ୍ରି କରନ୍ତୁ"},
    "sec_sell_sub": {
        "en": "Know the market rate and save what is damaged.",
        "hi": "बाज़ार भाव जानें और खराब उपज से भी कमाई करें।",
        "or": "ବଜାର ଦର ଜାଣନ୍ତୁ ଏବଂ ଖରାପ ଉପଜରୁ ମଧ୍ୟ ଲାଭ କରନ୍ତୁ।"},

    "tile_scan": {"en": "Scan a leaf", "hi": "पत्ती स्कैन करें", "or": "ପତ୍ର ସ୍କାନ୍ କରନ୍ତୁ"},
    "tile_scan_d": {"en": "Find the disease and how severe it is.", "hi": "रोग और उसकी गंभीरता पता करें।", "or": "ରୋଗ ଏବଂ ଏହାର ଗମ୍ଭୀରତା ଜାଣନ୍ତୁ।"},
    "tile_scan_b": {"en": "Open scanner", "hi": "स्कैनर खोलें", "or": "ସ୍କାନର୍ ଖୋଲନ୍ତୁ"},
    "tile_weather": {"en": "Weather risk", "hi": "मौसम जोखिम", "or": "ପାଣିପାଗ ବିପଦ"},
    "tile_weather_d": {"en": "See which diseases today's weather favours.", "hi": "आज का मौसम किन रोगों के लिए अनुकूल है देखें।", "or": "ଆଜିର ପାଣିପାଗ କେଉଁ ରୋଗ ପାଇଁ ଅନୁକୂଳ ଦେଖନ୍ତୁ।"},
    "tile_weather_b": {"en": "Check risk", "hi": "जोखिम देखें", "or": "ବିପଦ ଦେଖନ୍ତୁ"},
    "tile_rem": {"en": "Remedies", "hi": "उपचार", "or": "ଉପଚାର"},
    "tile_rem_d": {"en": "Get treatment steps for your crop.", "hi": "अपनी फसल के लिए इलाज के चरण पाएँ।", "or": "ଆପଣଙ୍କ ଫସଲ ପାଇଁ ଉପଚାର ପଦକ୍ଷେପ ପାଆନ୍ତୁ।"},
    "tile_rem_b": {"en": "See remedies", "hi": "उपचार देखें", "or": "ଉପଚାର ଦେଖନ୍ତୁ"},
    "tile_shops": {"en": "Nearby shops", "hi": "नज़दीकी दुकानें", "or": "ନିକଟସ୍ଥ ଦୋକାନ"},
    "tile_shops_d": {"en": "Find where to buy the chemicals.", "hi": "दवा कहाँ मिलेगी यह खोजें।", "or": "ଔଷଧ କେଉଁଠି ମିଳିବ ଖୋଜନ୍ତୁ।"},
    "tile_shops_b": {"en": "Find shops", "hi": "दुकानें खोजें", "or": "ଦୋକାନ ଖୋଜନ୍ତୁ"},
    "tile_prices": {"en": "Crop prices", "hi": "फसल के भाव", "or": "ଫସଲ ଦର"},
    "tile_prices_d": {"en": "Check market rates before you sell.", "hi": "बेचने से पहले बाज़ार भाव देखें।", "or": "ବିକ୍ରି ପୂର୍ବରୁ ବଜାର ଦର ଦେଖନ୍ତୁ।"},
    "tile_prices_b": {"en": "See prices", "hi": "भाव देखें", "or": "ଦର ଦେଖନ୍ତୁ"},
    "tile_salvage": {"en": "Salvage", "hi": "बचाव (सैल्वेज)", "or": "ସାଲଭେଜ୍"},
    "tile_salvage_d": {"en": "Turn damaged produce into value.", "hi": "खराब उपज को मूल्यवान बनाएँ।", "or": "ଖରାପ ଉପଜକୁ ମୂଲ୍ୟବାନ କରନ୍ତୁ।"},
    "tile_salvage_b": {"en": "Salvage produce", "hi": "उपज बचाएँ", "or": "ଉପଜ ସଂରକ୍ଷଣ କରନ୍ତୁ"},
    "link_unavail": {"en": "Link unavailable", "hi": "लिंक उपलब्ध नहीं", "or": "ଲିଙ୍କ୍ ଉପଲବ୍ଧ ନାହିଁ"},
    "page_nf": {"en": "Page not found", "hi": "पेज नहीं मिला", "or": "ପୃଷ୍ଠା ମିଳିଲା ନାହିଁ"},

    "sec_glance": {"en": "Your farm at a glance", "hi": "एक नज़र में आपका खेत", "or": "ଏକ ନଜରରେ ଆପଣଙ୍କ ଚାଷଜମି"},
    "sample": {"en": "Sample data", "hi": "नमूना डेटा", "or": "ନମୁନା ତଥ୍ୟ"},
    "stat_scans": {"en": "Scans done", "hi": "स्कैन किए गए", "or": "ସ୍କାନ୍ ସଂଖ୍ୟା"},
    "stat_hd": {"en": "Healthy / diseased", "hi": "स्वस्थ / रोगग्रस्त", "or": "ସୁସ୍ଥ / ରୋଗଗ୍ରସ୍ତ"},
    "stat_common": {"en": "Most common disease", "hi": "सबसे आम रोग", "or": "ସବୁଠାରୁ ସାଧାରଣ ରୋଗ"},
    "stat_damage": {"en": "Average damage", "hi": "औसत नुकसान", "or": "ହାରାହାରି କ୍ଷତି"},
    "none": {"en": "None", "hi": "कोई नहीं", "or": "କିଛି ନାହିଁ"},
    "sec_recent": {"en": "Recent scans", "hi": "हाल के स्कैन", "or": "ସାମ୍ପ୍ରତିକ ସ୍କାନ୍"},
    "damage": {"en": "{n}% damage", "hi": "{n}% नुकसान", "or": "{n}% କ୍ଷତି"},
    "healthy": {"en": "Healthy", "hi": "स्वस्थ", "or": "ସୁସ୍ଥ"},
    "sec_tip": {"en": "Tip of the day", "hi": "आज की सलाह", "or": "ଆଜିର ପରାମର୍ଶ"},
    "tip0": {"en": "Water in the early morning. Wet leaves overnight invite fungus.",
             "hi": "सुबह जल्दी सिंचाई करें। रात भर गीली पत्तियाँ फफूंद को बुलावा देती हैं।",
             "or": "ସକାଳୁ ଜଳସେଚନ କରନ୍ତୁ। ରାତିସାରା ଓଦା ପତ୍ର ଫଙ୍ଗସ୍‌କୁ ଡାକିଆଣେ।"},
    "tip1": {"en": "Remove and burn infected leaves instead of leaving them on the field.",
             "hi": "संक्रमित पत्तियाँ खेत में छोड़ने के बजाय हटाकर जला दें।",
             "or": "ସଂକ୍ରମିତ ପତ୍ର ଖେତରେ ଛାଡ଼ିବା ବଦଳରେ ହଟାଇ ଜଳାଇ ଦିଅନ୍ତୁ।"},
    "tip2": {"en": "Rotate crops each season so soil-borne diseases can't build up.",
             "hi": "हर मौसम में फसल बदलें ताकि मिट्टी के रोग न बढ़ें।",
             "or": "ପ୍ରତି ଋତୁରେ ଫସଲ ବଦଳାନ୍ତୁ ଯେପରି ମାଟିଜନିତ ରୋଗ ବଢ଼ିବ ନାହିଁ।"},
    "tip3": {"en": "Space plants well. Good airflow dries leaves faster and cuts disease.",
             "hi": "पौधों के बीच उचित दूरी रखें। अच्छी हवा से पत्तियाँ जल्दी सूखती हैं और रोग घटता है।",
             "or": "ଗଛ ମଧ୍ୟରେ ଉଚିତ ଦୂରତା ରଖନ୍ତୁ। ଭଲ ପବନରେ ପତ୍ର ଶୀଘ୍ର ଶୁଖେ ଏବଂ ରୋଗ କମେ।"},
    "tip4": {"en": "Always read the waiting period on a pesticide label before harvesting.",
             "hi": "कटाई से पहले कीटनाशक के लेबल पर लिखा प्रतीक्षा समय ज़रूर पढ़ें।",
             "or": "ଅମଳ ପୂର୍ବରୁ କୀଟନାଶକ ଲେବଲରେ ଲେଖାଥିବା ଅପେକ୍ଷା ସମୟ ନିଶ୍ଚୟ ପଢ଼ନ୍ତୁ।"},

    "w_clear": {"en": "Clear sky", "hi": "साफ आसमान", "or": "ଖୋଲା ଆକାଶ"},
    "w_partly": {"en": "Partly cloudy", "hi": "आंशिक बादल", "or": "ଆଂଶିକ ମେଘୁଆ"},
    "w_fog": {"en": "Foggy", "hi": "कोहरा", "or": "କୁହୁଡ଼ି"},
    "w_rain": {"en": "Rain", "hi": "बारिश", "or": "ବର୍ଷା"},
    "w_snow": {"en": "Snow", "hi": "बर्फबारी", "or": "ବରଫ ପଡ଼ା"},
    "w_storm": {"en": "Thunderstorm", "hi": "आंधी-तूफ़ान", "or": "ବଜ୍ରପାତ ସହ ଝଡ଼"},
    "w_mixed": {"en": "Mixed weather", "hi": "मिला-जुला मौसम", "or": "ମିଶ୍ରିତ ପାଣିପାଗ"},

    # ---------- Remedies page ----------
    "rem_title": {"en": "Remedies", "hi": "उपचार सलाह", "or": "ଉପଚାର ପରାମର୍ଶ"},
    "rem_sub": {"en": "Pick your crop and the problem, then see what to do.",
                "hi": "अपनी फसल और रोग चुनें, फिर इलाज के चरण देखें।",
                "or": "ଆପଣଙ୍କ ଫସଲ ଓ ରୋଗ ବାଛନ୍ତୁ, ତା'ପରେ କ'ଣ କରିବେ ଦେଖନ୍ତୁ।"},
    "pick_crop": {"en": "Crop", "hi": "फसल चुनें", "or": "ଫସଲ ବାଛନ୍ତୁ"},
    "pick_cond": {"en": "Disease / condition", "hi": "रोग / स्थिति चुनें", "or": "ରୋଗ / ଅବସ୍ଥା ବାଛନ୍ତୁ"},
    "use_sev": {"en": "I know how much of the leaf is damaged", "hi": "मुझे पत्ती का नुकसान पता है", "or": "ପତ୍ରର କେତେ କ୍ଷତି ହୋଇଛି ମୁଁ ଜାଣେ"},
    "sev_label": {"en": "Affected leaf area (%)", "hi": "प्रभावित पत्ती क्षेत्र (%)", "or": "ପ୍ରଭାବିତ ପତ୍ର କ୍ଷେତ୍ର (%)"},
    "h_summary": {"en": "About this problem", "hi": "इस समस्या के बारे में", "or": "ଏହି ସମସ୍ୟା ବିଷୟରେ"},
    "h_immediate": {"en": "Do this now", "hi": "तुरंत करें", "or": "ତୁରନ୍ତ କରନ୍ତୁ"},
    "h_organic": {"en": "Organic options", "hi": "जैविक उपाय", "or": "ଜୈବିକ ଉପାୟ"},
    "h_chemical": {"en": "Chemical options", "hi": "रासायनिक उपाय", "or": "ରାସାୟନିକ ଉପାୟ"},
    "h_prevent": {"en": "Prevention", "hi": "रोकथाम", "or": "ପ୍ରତିରୋଧ"},
    "photos_btn": {"en": "🔎 Search leaf photos", "hi": "🔎 पत्ती की तस्वीरें खोजें", "or": "🔎 ପତ୍ରର ଫଟୋ ଖୋଜନ୍ତୁ"},
    "only_en": {
        "en": "",
        "hi": "इस रोग का हिंदी अनुवाद अभी उपलब्ध नहीं है; विवरण अंग्रेज़ी में दिखाया जा रहा है।",
        "or": "ଏହି ରୋଗର ଓଡ଼ିଆ ଅନୁବାଦ ଏପର୍ଯ୍ୟନ୍ତ ଉପଲବ୍ଧ ନାହିଁ; ବିବରଣୀ ଇଂରାଜୀରେ ଦେଖାଯାଉଛି।"},
    "disclaimer": {
        "en": "Chemical names are general guidance only. Doses, permitted products and waiting periods vary by region and crop stage. Always follow the product label and consult your local agriculture officer / KVK before spraying.",
        "hi": "रसायनों के नाम केवल सामान्य मार्गदर्शन हैं। मात्रा, अनुमत उत्पाद और प्रतीक्षा समय क्षेत्र और फसल की अवस्था के अनुसार बदलते हैं। छिड़काव से पहले हमेशा उत्पाद का लेबल पढ़ें और अपने स्थानीय कृषि अधिकारी / केवीके से सलाह लें।",
        "or": "ରାସାୟନିକ ନାମଗୁଡ଼ିକ କେବଳ ସାଧାରଣ ମାର୍ଗଦର୍ଶନ। ମାତ୍ରା, ଅନୁମୋଦିତ ଉତ୍ପାଦ ଏବଂ ଅପେକ୍ଷା ସମୟ ଅଞ୍ଚଳ ଓ ଫସଲ ଅବସ୍ଥା ଅନୁସାରେ ଭିନ୍ନ ହୁଏ। ସ୍ପ୍ରେ କରିବା ପୂର୍ବରୁ ସର୍ବଦା ଉତ୍ପାଦ ଲେବଲ୍ ପଢ଼ନ୍ତୁ ଏବଂ ଆପଣଙ୍କ ସ୍ଥାନୀୟ କୃଷି ଅଧିକାରୀ / କେଭିକେ ସହ ପରାମର୍ଶ କରନ୍ତୁ।"},

    # ---------- Salvage page ----------
    "sal_title": {"en": "Salvage Engine", "hi": "सैल्वेज इंजन", "or": "ସାଲଭେଜ୍ ଇଞ୍ଜିନ୍"},
    "sal_sub": {
        "en": "Turn damaged produce into value instead of throwing it away.",
        "hi": "खराब उपज को फेंकने के बजाय उससे कमाई करें।",
        "or": "ଖରାପ ଉପଜକୁ ଫିଙ୍ଗିବା ବଦଳରେ ଏଥିରୁ ଲାଭ କରନ୍ତୁ।"},
    "sal_crop": {"en": "Crop", "hi": "फसल", "or": "ଫସଲ"},
    "sal_damage": {"en": "Damage (%)", "hi": "नुकसान (%)", "or": "କ୍ଷତି (%)"},
    "sal_qty": {"en": "Quantity (kg)", "hi": "मात्रा (किलो)", "or": "ପରିମାଣ (କିଲୋ)"},
    "sal_mould": {
        "en": "The produce has visible mould, rot or a bad smell",
        "hi": "उपज पर साफ दिखने वाली फफूंद, सड़न या बदबू है",
        "or": "ଉପଜରେ ଦେଖାଯାଉଥିବା ଫଙ୍ଗସ୍, ପଚା ବା ଦୁର୍ଗନ୍ଧ ଅଛି"},
    "sal_pest": {
        "en": "I sprayed a pesticide/fungicide recently",
        "hi": "मैंने हाल ही में कीटनाशक/फफूंदनाशक छिड़का है",
        "or": "ମୁଁ ସମ୍ପ୍ରତି କୀଟନାଶକ/ଫଙ୍ଗିସାଇଡ୍ ସ୍ପ୍ରେ କରିଛି"},
    "sal_heavy": {
        "en": "Heavy damage or spoilage: not for food",
        "hi": "भारी नुकसान या सड़न: खाने के लिए नहीं",
        "or": "ଅତ୍ୟଧିକ କ୍ଷତି ବା ପଚିବା: ଖାଇବା ପାଇଁ ନୁହେଁ"},
    "sal_nonfood": {
        "en": "Non-food options (waste to value)",
        "hi": "गैर-खाद्य विकल्प (कचरे से कमाई)",
        "or": "ଅଖାଦ୍ୟ ବିକଳ୍ପ (ବର୍ଜ୍ୟରୁ ମୂଲ୍ୟ)"},
    "sal_compost": {"en": "Compost", "hi": "खाद (कंपोस्ट)", "or": "କମ୍ପୋଷ୍ଟ"},
    "sal_step_chop": {"en": "Chop the produce", "hi": "उपज को काट लें", "or": "ଉପଜକୁ କାଟି ଦିଅନ୍ତୁ"},
    "sal_step_layer": {
        "en": "Layer with dry leaves or straw",
        "hi": "सूखी पत्तियों या भूसे के साथ परत बनाएँ",
        "or": "ଶୁଖିଲା ପତ୍ର ବା ନଡ଼ା ସହ ସ୍ତର ଦିଅନ୍ତୁ"},
}


# ---------- Shared translation functions ----------

_CACHE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "auto_translations.json")
_lock = threading.Lock()
_PLACEHOLDER = re.compile(r"\{[A-Za-z_][A-Za-z0-9_]*\}")


def _load_disk():
    try:
        with open(_CACHE_FILE, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


_disk = _load_disk()


def _save_disk():
    """Write the cache safely (temp file, then replace) so it is never half-written."""
    try:
        with _lock:
            tmp = _CACHE_FILE + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(_disk, f, ensure_ascii=False)
            os.replace(tmp, _CACHE_FILE)
    except Exception:
        pass


def language_picker():
    return language_selector()


def register(translations=None):
    """Register translations using language-first dictionaries."""
    if not translations:
        return
    for lang, entries in translations.items():
        for key, value in entries.items():
            S.setdefault(key, {})[lang] = value


def auto(text, lang=None):
    """Translate ANY English text into the chosen language (saved after the first time)."""
    lang = lang or get_lang()
    if lang == "en" or text is None:
        return text
    text = str(text)
    if not text.strip() or GoogleTranslator is None:
        return text
    k = f"{lang}|{text}"
    if k in _disk:
        return _disk[k]
    try:
        out = GoogleTranslator(source="en", target=lang).translate(text)
    except Exception:
        return text
    if out:
        _disk[k] = out
        _save_disk()
        return out
    return text


def prefetch(keys):
    """Translate many short labels at once (one network call) and save them."""
    lang = get_lang()
    if lang == "en" or GoogleTranslator is None:
        return
    missing = [k for k in dict.fromkeys(keys)
               if isinstance(k, str) and k.strip()
               and not S.get(k, {}).get(lang) and f"{lang}|{k}" not in _disk]
    if not missing:
        return
    try:
        outs = GoogleTranslator(source="en", target=lang).translate_batch(missing)
        for k, o in zip(missing, outs):
            if o:
                _disk[f"{lang}|{k}"] = o
        _save_disk()
    except Exception:
        pass


def _collect(obj, out):
    if isinstance(obj, str):
        out.append(obj)
    elif isinstance(obj, dict):
        if "en" in obj and isinstance(obj["en"], str):
            out.append(obj["en"])
        else:
            for v in obj.values():
                _collect(v, out)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            _collect(v, out)


def prefetch_deep(obj):
    """Translate every English string inside a dict/list in ONE call.
    Use it on salvage_data before rendering so the page loads fast."""
    texts = []
    _collect(obj, texts)
    prefetch(texts)


def loc(value, lang=None):
    """Return the right-language text for ANY piece of data.

    - {"en": ..., "hi": ..., "or": ...}  -> picks the chosen language
      (auto-translates the English if that language is missing)
    - "plain english string"             -> auto-translated
    - list / tuple / dict of the above   -> translated item by item
    """
    lang = lang or get_lang()
    if isinstance(value, str):
        return value if lang == "en" else auto(value, lang)
    if isinstance(value, dict):
        if "en" in value and isinstance(value["en"], str):
            return value.get(lang) or (value["en"] if lang == "en" else auto(value["en"], lang))
        return {k: loc(v, lang) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [loc(v, lang) for v in value]
    return value


def t(key, **kw):
    """Hand-written translation first, then automatic translation, then English.

    The key can be a short key from S ("sal_title") OR any plain English
    sentence ("Damage (%)"); both work, so nothing is ever left in English.
    """
    lang = get_lang()
    d = S.get(key, {})
    s = d.get(lang)
    if s:
        try:
            return s.format(**kw) if kw else s
        except Exception:
            return s
    en = d.get("en") or key
    if lang == "en":
        template = en
    else:
        template = auto(en, lang)
        # If the translator damaged a {placeholder}, fall back to English
        if set(_PLACEHOLDER.findall(template)) != set(_PLACEHOLDER.findall(en)):
            template = en
    try:
        return template.format(**kw) if kw else template
    except Exception:
        return template
