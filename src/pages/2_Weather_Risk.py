import streamlit as st
import requests
from streamlit_js_eval import get_geolocation

st.set_page_config(page_title="Agrisence AI - Weather & Risk", page_icon="🌦️", layout="centered")
from theme import apply_theme
from i18n import t, language_selector, register
from auth import require_login

apply_theme()
language_selector()   # shows the language box and keeps the choice on this page
require_login()

# ------------------------------------------------------------ translations for this page
register({
    "en": {
        "wr_tagline": "Smart Weather Insights & Agronomic Risk Assessment",
        "wr_search": "Search Farm Location (optional)",
        "wr_search_ph": "Leave empty to use your live location",
        "wr_loc_live": "Live Location",
        "wr_loc_search": "Searched Location",
        "wr_your_loc": "Your current location",
        "wr_not_found": "Could not find this location. Please check the spelling or try a nearby major town.",
        "wr_allow": "📍 Please allow location access in your browser, or search for a location above.",
        "wr_fetch_fail": "Could not fetch weather data right now. Please try again in a moment.",
        "wr_risk_label": "Disease Risk",
        "wr_risk_high": "High",
        "wr_risk_mod": "Moderate",
        "wr_risk_low": "Low",
        "wr_risk_unknown": "Unknown",
        "wr_msg_high": "High humidity and warm temperatures favor rapid fungal/bacterial disease spread (e.g., blight, mildew). Inspect crops closely and consider preventive fungicide application.",
        "wr_msg_mod": "Conditions are somewhat favorable for disease development. Monitor crops regularly.",
        "wr_msg_low": "Current conditions are less favorable for common fungal disease spread.",
        "wr_msg_unknown": "Could not fetch weather data.",
        "wr_outlook": "📅 5-Day Crop Outlook",
    },
    "hi": {
        "wr_tagline": "स्मार्ट मौसम जानकारी और कृषि जोखिम आकलन",
        "wr_search": "खेत का स्थान खोजें (वैकल्पिक)",
        "wr_search_ph": "अपना लाइव स्थान उपयोग करने के लिए खाली छोड़ें",
        "wr_loc_live": "लाइव स्थान",
        "wr_loc_search": "खोजा गया स्थान",
        "wr_your_loc": "आपका वर्तमान स्थान",
        "wr_not_found": "यह स्थान नहीं मिला। कृपया वर्तनी जाँचें या किसी नज़दीकी बड़े शहर को आज़माएँ।",
        "wr_allow": "📍 कृपया अपने ब्राउज़र में लोकेशन की अनुमति दें, या ऊपर कोई स्थान खोजें।",
        "wr_fetch_fail": "अभी मौसम की जानकारी नहीं मिल सकी। कृपया थोड़ी देर बाद फिर प्रयास करें।",
        "wr_risk_label": "रोग जोखिम",
        "wr_risk_high": "अधिक",
        "wr_risk_mod": "मध्यम",
        "wr_risk_low": "कम",
        "wr_risk_unknown": "अज्ञात",
        "wr_msg_high": "अधिक नमी और गर्म तापमान फफूंद/जीवाणु रोगों (जैसे झुलसा, फफूंदी) के तेज़ी से फैलने में सहायक होते हैं। फसल का बारीकी से निरीक्षण करें और बचाव के लिए फफूंदनाशक के छिड़काव पर विचार करें।",
        "wr_msg_mod": "परिस्थितियाँ रोग के विकास के लिए कुछ हद तक अनुकूल हैं। फसल की नियमित निगरानी करें।",
        "wr_msg_low": "वर्तमान परिस्थितियाँ आम फफूंद रोगों के फैलाव के लिए कम अनुकूल हैं।",
        "wr_msg_unknown": "मौसम की जानकारी नहीं मिल सकी।",
        "wr_outlook": "📅 5 दिन का फसल पूर्वानुमान",
    },
    "or": {
        "wr_tagline": "ସ୍ମାର୍ଟ ପାଣିପାଗ ସୂଚନା ଏବଂ କୃଷି ବିପଦ ମୂଲ୍ୟାୟନ",
        "wr_search": "ଚାଷଜମିର ସ୍ଥାନ ଖୋଜନ୍ତୁ (ଐଚ୍ଛିକ)",
        "wr_search_ph": "ଆପଣଙ୍କ ଲାଇଭ୍ ସ୍ଥାନ ବ୍ୟବହାର ପାଇଁ ଖାଲି ଛାଡ଼ନ୍ତୁ",
        "wr_loc_live": "ଲାଇଭ୍ ସ୍ଥାନ",
        "wr_loc_search": "ଖୋଜା ଯାଇଥିବା ସ୍ଥାନ",
        "wr_your_loc": "ଆପଣଙ୍କ ବର୍ତ୍ତମାନ ସ୍ଥାନ",
        "wr_not_found": "ଏହି ସ୍ଥାନ ମିଳିଲା ନାହିଁ। ଦୟାକରି ବନାନ ଯାଞ୍ଚ କରନ୍ତୁ କିମ୍ବା ନିକଟସ୍ଥ କୌଣସି ବଡ଼ ସହର ଚେଷ୍ଟା କରନ୍ତୁ।",
        "wr_allow": "📍 ଦୟାକରି ଆପଣଙ୍କ ବ୍ରାଉଜରରେ ଲୋକେସନ୍ ଅନୁମତି ଦିଅନ୍ତୁ, କିମ୍ବା ଉପରେ କୌଣସି ସ୍ଥାନ ଖୋଜନ୍ତୁ।",
        "wr_fetch_fail": "ବର୍ତ୍ତମାନ ପାଣିପାଗ ତଥ୍ୟ ମିଳିପାରିଲା ନାହିଁ। ଦୟାକରି କିଛି ସମୟ ପରେ ପୁଣି ଚେଷ୍ଟା କରନ୍ତୁ।",
        "wr_risk_label": "ରୋଗ ବିପଦ",
        "wr_risk_high": "ଅଧିକ",
        "wr_risk_mod": "ମଧ୍ୟମ",
        "wr_risk_low": "କମ୍",
        "wr_risk_unknown": "ଅଜଣା",
        "wr_msg_high": "ଅଧିକ ଆର୍ଦ୍ରତା ଏବଂ ଗରମ ତାପମାତ୍ରା ଫଙ୍ଗସ୍/ଜୀବାଣୁ ରୋଗ (ଯେପରି ଝଲସା, ମିଲଡ୍ୟୁ) ଶୀଘ୍ର ବ୍ୟାପିବାରେ ସହାୟକ। ଫସଲ ଭଲ ଭାବରେ ପରୀକ୍ଷା କରନ୍ତୁ ଏବଂ ପ୍ରତିରୋଧ ପାଇଁ ଫଙ୍ଗିସାଇଡ୍ ସ୍ପ୍ରେ କରିବାକୁ ବିଚାର କରନ୍ତୁ।",
        "wr_msg_mod": "ପରିସ୍ଥିତି ରୋଗ ବିକାଶ ପାଇଁ କିଛି ପରିମାଣରେ ଅନୁକୂଳ। ଫସଲ ନିୟମିତ ନିରୀକ୍ଷଣ କରନ୍ତୁ।",
        "wr_msg_low": "ବର୍ତ୍ତମାନ ପରିସ୍ଥିତି ସାଧାରଣ ଫଙ୍ଗସ୍ ରୋଗ ବ୍ୟାପିବା ପାଇଁ କମ୍ ଅନୁକୂଳ।",
        "wr_msg_unknown": "ପାଣିପାଗ ତଥ୍ୟ ମିଳିପାରିଲା ନାହିଁ।",
        "wr_outlook": "📅 ୫ ଦିନର ଫସଲ ପୂର୍ବାନୁମାନ",
    },
})

# ------------------------------------------------------------ styling
st.markdown("""
    <style>
    .main-weather-card {
        background: linear-gradient(135deg, #2b5876 0%, #4e4376 100%);
        padding: 25px;
        border-radius: 20px;
        color: white;
        box-shadow: 0 10px 25px rgba(0,0,0,0.15);
        margin-bottom: 20px;
    }
    .risk-banner-high {
        background-color: #ffebee; color: #c62828; padding: 15px; border-radius: 12px;
        border-left: 6px solid #c62828; font-weight: 500; margin-bottom: 20px;
    }
    .risk-banner-mod {
        background-color: #fff8e1; color: #f57f17; padding: 15px; border-radius: 12px;
        border-left: 6px solid #f57f17; font-weight: 500; margin-bottom: 20px;
    }
    .risk-banner-low {
        background-color: #e8f5e9; color: #2e7d32; padding: 15px; border-radius: 12px;
        border-left: 6px solid #2e7d32; font-weight: 500; margin-bottom: 20px;
    }
    .forecast-container {
        background-color: #f8f9fa; padding: 15px; border-radius: 15px;
        border: 1px solid #e9ecef; text-align: center;
    }
    </style>
""", unsafe_allow_html=True)

UA = {"User-Agent": "AgriSense-student-project"}
OPEN_METEO = "https://api.open-meteo.com/v1/forecast"


def describe(code):
    """Weather code -> translation key (same keys Home.py uses)"""
    if code == 0: return "w_clear"
    if code in (1, 2, 3): return "w_partly"
    if code in (45, 48): return "w_fog"
    if 51 <= code <= 67 or 80 <= code <= 82: return "w_rain"
    if 71 <= code <= 77: return "w_snow"
    if code >= 95: return "w_storm"
    return "w_mixed"


# ------------------------------------------------------------ location helpers
@st.cache_data(ttl=3600, show_spinner=False)
def reverse_place(lat, lon):
    try:
        r = requests.get("https://nominatim.openstreetmap.org/reverse", timeout=10,
                         params={"lat": lat, "lon": lon, "format": "json", "zoom": 14, "addressdetails": 1},
                         headers=UA).json()
        a = r.get("address", {})
        area = a.get("village") or a.get("suburb") or a.get("town") or a.get("hamlet") or ""
        city = a.get("city") or a.get("town") or a.get("county") or a.get("state_district") or ""
        names = list(dict.fromkeys([p for p in [area, city, a.get("state", "")] if p]))
        if names:
            return ", ".join(names)
    except Exception:
        pass
    try:
        r = requests.get("https://api.bigdatacloud.net/data/reverse-geocode-client", timeout=10,
                         params={"latitude": lat, "longitude": lon, "localityLanguage": "en"}).json()
        names = list(dict.fromkeys([p for p in [r.get("locality"), r.get("city"), r.get("principalSubdivision")] if p]))
        if names:
            return ", ".join(names)
    except Exception:
        pass
    return None


@st.cache_data(ttl=3600, show_spinner=False)
def geocode(query):
    try:
        r = requests.get("https://nominatim.openstreetmap.org/search", timeout=10,
                         params={"q": query, "format": "json", "limit": 1}, headers=UA).json()
        if r:
            return float(r[0]["lat"]), float(r[0]["lon"])
    except Exception:
        pass
    try:
        r = requests.get("https://geocoding-api.open-meteo.com/v1/search", timeout=10,
                         params={"name": query, "count": 1}).json()
        if r.get("results"):
            x = r["results"][0]
            return x["latitude"], x["longitude"]
    except Exception:
        pass
    return None


# ------------------------------------------------------------ weather (Open-Meteo, same as Home)
@st.cache_data(ttl=600, show_spinner=False)
def _weather_cached(lat, lon):
    j = requests.get(OPEN_METEO, timeout=12, params={
        "latitude": lat, "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,weather_code"}).json()["current"]
    return j["temperature_2m"], j["relative_humidity_2m"], j["weather_code"]


def get_weather(lat, lon):
    try:
        return _weather_cached(lat, lon)
    except Exception:
        return None


@st.cache_data(ttl=1800, show_spinner=False)
def _forecast_cached(lat, lon):
    h = requests.get(OPEN_METEO, timeout=12, params={
        "latitude": lat, "longitude": lon, "forecast_days": 5, "timezone": "auto",
        "hourly": "temperature_2m,relative_humidity_2m"}).json()["hourly"]
    days = {}
    for ts, temp, hum in zip(h["time"], h["temperature_2m"], h["relative_humidity_2m"]):
        if temp is None or hum is None:
            continue
        d = days.setdefault(ts.split("T")[0], {"t": [], "h": []})
        d["t"].append(temp)
        d["h"].append(hum)
    return [{"date": k, "temp": sum(v["t"]) / len(v["t"]), "humidity": sum(v["h"]) / len(v["h"])}
            for k, v in days.items()]


def get_forecast(lat, lon):
    try:
        return _forecast_cached(lat, lon)
    except Exception:
        return None


def assess_disease_risk(temp, humidity):
    """Returns a level key: high / mod / low / unknown (translated later)"""
    if humidity is None or temp is None:
        return "unknown"
    if humidity >= 80 and 20 <= temp <= 30:
        return "high"
    elif humidity >= 60 and 15 <= temp <= 32:
        return "mod"
    return "low"


BANNER = {"high": ("risk-banner-high", "🔴"), "mod": ("risk-banner-mod", "🟡"),
          "low": ("risk-banner-low", "🟢"), "unknown": ("risk-banner-low", "⚪")}
COLOR = {"high": "#c62828", "mod": "#f57f17", "low": "#2e7d32", "unknown": "#555555"}

# ------------------------------------------------------------ header
st.title("🌱 Agrisence AI")
st.caption(t("wr_tagline"))

# Live GPS: reuse what Home.py saved, and refresh it if the browser gives a new reading
gps = get_geolocation()
if gps and "coords" in gps:
    g_lat, g_lon = gps["coords"]["latitude"], gps["coords"]["longitude"]
    if st.session_state.get("gps") != (g_lat, g_lon):
        st.session_state["gps"] = (g_lat, g_lon)
        st.session_state["lat"], st.session_state["lon"] = g_lat, g_lon
        st.session_state["place"] = reverse_place(round(g_lat, 4), round(g_lon, 4)) or "Your current location"

city_input = st.text_input(
    t("wr_search"),
    value="",
    placeholder=t("wr_search_ph"),
).strip()

# ------------------------------------------------------------ choose location
lat = lon = None
place = ""
location_type = ""

if city_input:
    found = geocode(city_input)
    if found:
        lat, lon = found
        place = reverse_place(round(lat, 4), round(lon, 4)) or city_input
        location_type = t("wr_loc_search")
    else:
        st.error(t("wr_not_found"))
        st.stop()
elif st.session_state.get("lat") is not None:
    lat, lon = st.session_state["lat"], st.session_state["lon"]
    place = st.session_state.get("place", "Your current location")
    if place == "Your current location":
        place = t("wr_your_loc")
    location_type = t("wr_loc_live")
else:
    st.info(t("wr_allow"))
    st.stop()

# ------------------------------------------------------------ weather + risk
w = get_weather(lat, lon)

if w is None:
    st.error(t("wr_fetch_fail"))
else:
    temp, humidity, code = w
    condition = t(describe(code))
    level = assess_disease_risk(temp, humidity)
    css_class, emoji = BANNER[level]

    st.markdown(f"""
        <div class="main-weather-card">
            <h3 style="margin:0; font-weight: 400; font-size: 1.1rem;">📍 {place} ({location_type})</h3>
            <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 15px;">
                <div>
                    <h1 style="font-size: 3.5rem; margin: 0; font-weight: 700;">{temp:.1f}°C</h1>
                    <p style="font-size: 1.2rem; margin: 5px 0 0 0; opacity: 0.9;">{condition}</p>
                </div>
                <div style="text-align: right; font-size: 1.1rem; opacity: 0.9;">
                    <p style="margin: 0;">💧 {t("humidity")}: <b>{humidity:.0f}%</b></p>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    st.markdown(
        f'<div class="{css_class}">{emoji} <b>{t("wr_risk_label")}: {t("wr_risk_" + level)}</b> — {t("wr_msg_" + level)}</div>',
        unsafe_allow_html=True)

    st.markdown(f"### {t('wr_outlook')}")
    forecast = get_forecast(lat, lon)
    if forecast:
        cols = st.columns(len(forecast))
        for col, day in zip(cols, forecast):
            d_level = assess_disease_risk(day["temp"], day["humidity"])
            _, d_emoji = BANNER[d_level]
            with col:
                st.markdown(f"""
                    <div class="forecast-container" title="{t('wr_msg_' + d_level)}">
                        <p style="margin:0; font-weight:600; font-size:0.9rem;">{day['date'][5:]}</p>
                        <p style="font-size:1.2rem; font-weight:bold; margin:8px 0;">{day['temp']:.1f}°C</p>
                        <p style="font-size:0.8rem; margin:0; color:#555;">💧 {day['humidity']:.0f}%</p>
                        <p style="margin:8px 0 0 0; font-weight:600; color:{COLOR[d_level]};">{d_emoji} {t('wr_risk_' + d_level)}</p>
                    </div>
                """, unsafe_allow_html=True)