import os, glob, datetime
import requests
import pandas as pd
import streamlit as st
from streamlit_js_eval import get_geolocation

from theme import apply_theme
from i18n import t, language_selector
from auth import require_login, get_history

st.set_page_config(page_title="AgriSense", page_icon="🌱", layout="wide")
apply_theme(home=True)
language_selector()
require_login()

HERE = os.path.dirname(os.path.abspath(__file__))
PAGES_DIR = "pages" if os.path.isdir(os.path.join(HERE, "pages")) else "PAGES"
HISTORY = os.path.join(os.path.dirname(HERE), "data", "scan_history.csv")
if not os.path.exists(HISTORY):
    HISTORY = os.path.join(HERE, "data", "scan_history.csv")

# ---------------------------------------------------------------- data helpers
IP_SERVICES = [
    ("https://ipapi.co/json/", "latitude", "longitude", "city"),
    ("https://ipwho.is/", "latitude", "longitude", "city"),
]


@st.cache_data(ttl=3600, show_spinner=False)
def _ip_location_cached():
    for url, la, lo, ci in IP_SERVICES:
        try:
            j = requests.get(url, timeout=10).json()
            return float(j[la]), float(j[lo]), j.get(ci, "")
        except Exception:
            continue
    raise RuntimeError("all location services failed")


def ip_location():
    try:
        return _ip_location_cached()
    except Exception:
        return None


@st.cache_data(ttl=900, show_spinner=False)
def _weather_cached(lat, lon):
    j = requests.get("https://api.open-meteo.com/v1/forecast", timeout=12, params={
        "latitude": lat, "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,weather_code"}).json()["current"]
    return j["temperature_2m"], j["relative_humidity_2m"], j["weather_code"]


def get_weather(lat, lon):
    try:
        return _weather_cached(lat, lon)
    except Exception:
        return None


def describe(code):
    """returns (translation key, icon)"""
    if code == 0: return "w_clear", "☀️"
    if code in (1, 2, 3): return "w_partly", "⛅"
    if code in (45, 48): return "w_fog", "🌫️"
    if 51 <= code <= 67 or 80 <= code <= 82: return "w_rain", "🌧️"
    if 71 <= code <= 77: return "w_snow", "❄️"
    if code >= 95: return "w_storm", "⛈️"
    return "w_mixed", "🌤️"


def load_history():
    rows = []
    for at, feature, details in get_history(st.session_state["user"]):
        if feature != "Disease scan":
            continue
        label, _, damage = details.rpartition(", damage ")
        crop, _, disease = label.partition("___")
        rows.append({"time": at, "crop": crop.replace("_", " "),
                     "disease": disease.replace("_", " "),
                     "severity": float(damage.rstrip("%"))})
    if rows:
        return pd.DataFrame(rows), False
    sample = pd.DataFrame([{"time": "Example", "crop": "Tomato",
                            "disease": "Early Blight", "severity": 28}])
    return sample, True

def find_page(prefix):
    folder = os.path.join(HERE, PAGES_DIR)
    hits = sorted(glob.glob(os.path.join(folder, prefix + "*.py")))
    return f"{PAGES_DIR}/{os.path.basename(hits[0])}" if hits else None


# ---------------------------------------------------------------- live location (browser GPS)
@st.cache_data(ttl=3600, show_spinner=False)
def reverse_place(lat, lon):
    try:
        r = requests.get("https://nominatim.openstreetmap.org/reverse", timeout=10,
                         params={"lat": lat, "lon": lon, "format": "json", "zoom": 14, "addressdetails": 1},
                         headers={"User-Agent": "AgriSense-student-project"}).json()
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


gps = get_geolocation()
if gps and "coords" in gps:
    g_lat, g_lon = gps["coords"]["latitude"], gps["coords"]["longitude"]
    if st.session_state.get("gps") != (g_lat, g_lon):
        st.session_state["gps"] = (g_lat, g_lon)
        st.session_state["lat"], st.session_state["lon"] = g_lat, g_lon
        st.session_state["place"] = reverse_place(round(g_lat, 4), round(g_lon, 4)) or "Your current location"
        st.rerun()

# ---------------------------------------------------------------- hero
loc = (st.session_state.get("lat"), st.session_state.get("lon"), st.session_state.get("place", ""))
if loc[0] is None:
    got = ip_location()
    if got:
        loc = got
w = get_weather(loc[0], loc[1]) if loc[0] is not None else None

chips = ""
if loc[0] is not None and loc[2]:
    chips += f'<div class="chip">📍 {loc[2]}</div>'
if w:
    wkey, icon = describe(w[2])
    chips += (f'<div class="chip">{icon} <b>{w[0]:.0f}°C</b> {t(wkey)}</div>'
              f'<div class="chip">💧 {t("humidity")} <b>{w[1]:.0f}%</b></div>')
else:
    chips += f'<div class="chip">{t("weather_unavail")}</div>'

hero_art = """<svg viewBox="0 0 200 200" width="190" height="190" aria-hidden="true">
<circle cx="100" cy="100" r="92" fill="rgba(255,255,255,.14)"/>
<path d="M100 170 C100 120 100 100 100 70" stroke="#C8F135" stroke-width="7" stroke-linecap="round" fill="none"/>
<path d="M100 120 C60 125 40 95 45 65 C80 65 100 90 100 120Z" fill="#C8F135"/>
<path d="M100 95 C140 100 160 70 155 40 C120 40 100 65 100 95Z" fill="#FFD23F"/>
<circle cx="100" cy="66" r="9" fill="#fff"/></svg>"""
st.markdown(f"""<div class="hero"><div><div class="brand">Agri<span>Sense</span></div>
<p>{t("tagline")}</p><div class="chips">{chips}</div></div>
<div class="hero-art">{hero_art}</div></div>""", unsafe_allow_html=True)

# ---------------------------------------------------------------- weather alert
if w and w[1] >= 80 and 18 <= w[0] <= 30:
    st.markdown(f'<div class="alert warn">{t("alert_warn")}</div>', unsafe_allow_html=True)
elif w:
    st.markdown(f'<div class="alert ok">{t("alert_ok")}</div>', unsafe_allow_html=True)


# ---------------------------------------------------------------- feature tiles
def tile_row(items):
    cols = st.columns(4)
    for col, (ic, k, cls, path) in zip(cols, items):
        with col:
            st.markdown(f'<div class="tile {cls}"><div class="ic">{ic}</div><h3>{t(k)}</h3><p>{t(k + "_d")}</p></div>',
                        unsafe_allow_html=True)
            if path:
                try:
                    st.page_link(path, label=t(k + "_b"))
                except Exception:
                    st.caption(t("link_unavail"))
            else:
                st.caption(t("page_nf"))


st.markdown(f'<div class="sec">{t("sec_protect")}</div><div class="secsub">{t("sec_protect_sub")}</div>', unsafe_allow_html=True)
tile_row([
    ("🔍", "tile_scan", "g-green", find_page("1_")),
    ("🌦️", "tile_weather", "g-blue", find_page("2_")),
    ("💊", "tile_rem", "g-sun", find_page("3_")),
    ("🏪", "tile_shops", "g-coral", find_page("4_")),
])

st.markdown(f'<div class="sec">{t("sec_sell")}</div><div class="secsub">{t("sec_sell_sub")}</div>', unsafe_allow_html=True)
tile_row([
    ("📈", "tile_prices", "g-violet", find_page("5_")),
    ("♻️", "tile_salvage", "g-lime", find_page("Salvage")),
])

# ---------------------------------------------------------------- stats + history
df, is_sample = load_history()
badge = f'<span class="badge">{t("sample")}</span>' if is_sample else ""
st.markdown(f'<div class="sec">{t("sec_glance")}{badge}</div>', unsafe_allow_html=True)

total = len(df)
healthy = int((df["disease"].str.lower() == "healthy").sum())
diseased = total - healthy
top = df[df["disease"].str.lower() != "healthy"]["disease"].mode()
top = top.iloc[0] if len(top) else t("none")
avg = df[df["severity"] > 0]["severity"].mean()
avg = 0 if avg != avg else avg
stats = [("s1", total, t("stat_scans")), ("s2", f"{healthy} / {diseased}", t("stat_hd")),
         ("s3", top, t("stat_common")), ("s4", f"{avg:.0f}%", t("stat_damage"))]
for col, (cls, n, l) in zip(st.columns(4), stats):
    col.markdown(f'<div class="stat {cls}"><div class="n">{n}</div><div class="l">{l}</div></div>', unsafe_allow_html=True)

st.markdown(f'<div class="sec">{t("sec_recent")}</div>', unsafe_allow_html=True)
for _, r in df.head(5).iterrows():
    sev = float(r["severity"])
    dmg = t("damage", n=f"{sev:.0f}")
    if sev < 15:
        cls, label = "p-low", (t("healthy") if sev == 0 else dmg)
    elif sev < 40:
        cls, label = "p-mid", dmg
    else:
        cls, label = "p-high", dmg
    st.markdown(f'<div class="scan"><div class="em">🍃</div><div class="m"><b>{r["crop"]}: {r["disease"]}</b>'
                f'<span>{r["time"]}</span></div><div class="pill {cls}">{label}</div></div>', unsafe_allow_html=True)

# ---------------------------------------------------------------- tip
tip = t(f"tip{datetime.date.today().timetuple().tm_yday % 5}")
st.markdown(f'<div class="sec">{t("sec_tip")}</div><div class="tip">🌱 {tip}</div>', unsafe_allow_html=True)
