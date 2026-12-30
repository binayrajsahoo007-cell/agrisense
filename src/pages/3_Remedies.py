import os, glob
from urllib.parse import quote_plus
import requests
import streamlit as st

from i18n import t, language_selector, get_lang, auto, prefetch
from remedies import crops_map, get_remedy, parse_label
from remedies_i18n import translate_remedy, CROPS, CONDS
from auth import require_login

st.set_page_config(page_title="AgriSense · Remedies", page_icon="💊", layout="wide")
try:
    from theme import apply_theme
    apply_theme()
except Exception:
    pass
language_selector() 
require_login()

lang = get_lang()

HERE = os.path.dirname(os.path.abspath(__file__))


def find_page(prefix):
    hits = sorted(glob.glob(os.path.join(HERE, prefix + "*.py")))
    return f"pages/{os.path.basename(hits[0])}" if hits else None


@st.cache_data(ttl=900, show_spinner=False)
def live_weather(lat, lon):
    j = requests.get("https://api.open-meteo.com/v1/forecast", timeout=12, params={
        "latitude": lat, "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m"}).json()["current"]
    return {"temp_c": j["temperature_2m"], "humidity": j["relative_humidity_2m"]}


def crop_name(c):
    return c if lang == "en" else (CROPS.get(c, {}).get(lang) or auto(c))


def cond_name(label):
    c = parse_label(label)[1]
    return c if lang == "en" else (CONDS.get(c, {}).get(lang) or auto(c))


st.title("💊 " + t("rem_title"))
st.caption(t("rem_sub"))

cmap = crops_map()
crops = sorted(cmap)

# The Disease Detection page saves the scanned disease as "last_label"
pre = st.session_state.get("last_label")
default_crop = parse_label(pre)[0] if pre else crops[0]
if default_crop not in crops:
    default_crop = crops[0]

c1, c2 = st.columns(2)
with c1:
    crop = st.selectbox(t("pick_crop"), crops, index=crops.index(default_crop),
                        format_func=crop_name, key="rem_crop")
with c2:
    labels = cmap[crop]
    d_idx = labels.index(pre) if pre in labels else 0
    label = st.selectbox(t("pick_cond"), labels, index=d_idx,
                         format_func=cond_name, key=f"rem_cond_{crop}")

sev = None
if st.checkbox(t("use_sev"), key="rem_use_sev"):
    sev = st.slider(t("sev_label"), 0, 100, 20, key="rem_sev")

weather = None
if st.session_state.get("lat") is not None:
    try:
        weather = live_weather(st.session_state["lat"], st.session_state["lon"])
    except Exception:
        weather = None

rem, done = translate_remedy(get_remedy(label, sev, weather), label, lang)

# No hand-written translation for this disease: use the saved translations
# (crop, condition and notes are already translated above, so only the rest is needed)
if not done and lang != "en":
    rem = dict(rem)
    text_keys = ("summary",)
    list_keys = ("immediate", "organic", "chemical", "prevention")
    prefetch([rem[k] for k in text_keys if rem.get(k)] +
             [x for k in list_keys for x in rem.get(k, [])])
    for k in text_keys:
        if rem.get(k):
            rem[k] = auto(rem[k])
    for k in list_keys:
        rem[k] = [auto(x) for x in rem.get(k, [])]
    done = True

st.header(f"{rem['crop']}: {rem['condition']}")
if not done:
    st.info(t("only_en"))


def block(title, items):
    if items:
        st.subheader(title)
        for i in items:
            st.markdown(f"- {i}")


st.subheader(t("h_summary"))
st.write(rem["summary"])
if rem.get("severity_note"):
    st.warning(rem["severity_note"])
if rem.get("weather_note"):
    st.info(rem["weather_note"])

if not rem["healthy"]:
    block("🚨 " + t("h_immediate"), rem["immediate"])
    block("🌿 " + t("h_organic"), rem["organic"])
    block("🧪 " + t("h_chemical"), rem["chemical"])
block("🛡️ " + t("h_prevent"), rem["prevention"])

b1, b2 = st.columns(2)
with b1:
    q = quote_plus(f"{parse_label(label)[0]} {parse_label(label)[1]} leaf")
    st.link_button(t("photos_btn"), f"https://www.google.com/search?tbm=isch&q={q}")
with b2:
    shops = find_page("4_")
    if shops:
        try:
            st.page_link(shops, label="🏪 " + t("tile_shops_b"))
        except Exception:
            pass

st.caption(t("disclaimer"))
