import sys
from pathlib import Path

import streamlit as st

sys.path.append(str(Path(__file__).resolve().parent.parent))

st.set_page_config(page_title="Crop Prices | AgriSense", page_icon="📈", layout="wide")
from theme import apply_theme
from i18n import language_picker, prefetch, register, t, auto
from auth import require_login

apply_theme()
language_picker()
require_login()

from mandi import CROPS, STATES, get_prices

# (English, Hindi, Odia). Any text not listed here is translated automatically.
_T = [
    ("Check what your crop is selling for in markets (mandis) before you decide where and at what price to sell.",
     "फैसला करने से पहले देखें कि आपकी फसल मंडियों में किस भाव बिक रही है, ताकि सही जगह और सही दाम पर बेच सकें।",
     "କେଉଁଠି ଓ କେତେ ଦାମରେ ବିକିବେ ସ୍ଥିର କରିବା ପୂର୍ବରୁ ଦେଖନ୍ତୁ ଆପଣଙ୍କ ଫସଲ ମଣ୍ଡିରେ କେତେ ଦରରେ ବିକ୍ରି ହେଉଛି।"),
    ("State", "राज्य", "ରାଜ୍ୟ"),
    ("Crop", "फसल", "ଫସଲ"),
    ("District", "ज़िला", "ଜିଲ୍ଲା"),
    ("All districts", "सभी ज़िले", "ସମସ୍ତ ଜିଲ୍ଲା"),
    ("Best market today", "आज का सबसे अच्छा बाज़ार", "ଆଜିର ସର୍ବୋତ୍ତମ ବଜାର"),
    ("Best price", "सबसे अच्छा भाव", "ସର୍ବୋତ୍ତମ ଦର"),
    ("quintal", "क्विंटल", "କ୍ୱିଣ୍ଟାଲ"),
    ("Average across markets", "सभी बाज़ारों का औसत", "ସବୁ ବଜାରର ହାରାହାରି"),
    ("Market", "बाज़ार", "ବଜାର"),
    ("Variety", "किस्म", "ପ୍ରକାର"),
    ("Date", "तारीख", "ତାରିଖ"),
    ("Min", "न्यूनतम", "ସର୍ବନିମ୍ନ"),
    ("Max", "अधिकतम", "ସର୍ବାଧିକ"),
    ("Common price", "सामान्य भाव", "ସାଧାରଣ ଦର"),
    ("₹ per kg", "₹ प्रति किलो", "₹ ପ୍ରତି କେଜି"),
    ("Estimate your earning", "अपनी कमाई का अनुमान लगाएं", "ଆପଣଙ୍କ ଆୟର ଅନୁମାନ"),
    ("Market to sell at", "बेचने के लिए बाज़ार", "ବିକ୍ରି ପାଇଁ ବଜାର"),
    ("Quantity (quintals)", "मात्रा (क्विंटल)", "ପରିମାଣ (କ୍ୱିଣ୍ଟାଲ)"),
    ("Transport + other cost (₹, total)", "ढुलाई और अन्य खर्च (₹, कुल)", "ପରିବହନ ଓ ଅନ୍ୟ ଖର୍ଚ୍ଚ (₹, ମୋଟ)"),
    ("Expected sale value", "बिक्री से अपेक्षित राशि", "ବିକ୍ରିରୁ ଅନୁମାନିତ ରାଶି"),
    ("After transport cost", "ढुलाई खर्च के बाद", "ପରିବହନ ଖର୍ଚ୍ଚ ପରେ"),
]
register({"hi": {r[0]: r[1] for r in _T}, "or": {r[0]: r[2] for r in _T}})

st.title("📈 " + t("Crop prices"))
st.caption(t("Check what your crop is selling for in markets (mandis) before you decide where and at what price to sell."))


@st.cache_data(ttl=1800, show_spinner=False)
def load(state, crop):
    return get_prices(state, crop)


prefetch(list(STATES) + list(CROPS))
c1, c2 = st.columns(2)
state = c1.selectbox(t("State"), STATES, index=STATES.index("Odisha"), format_func=t)
crop = c2.selectbox(t("Crop"), CROPS, format_func=t)

with st.spinner("..."):
    df, source, note = load(state, crop)

if source == "sample":
    st.warning(t("Showing SAMPLE prices for the prototype. Add a data.gov.in API key to see live market prices."))
else:
    st.success(t("Live wholesale prices from government market data (Agmarknet via data.gov.in)"))

if df.empty:
    st.info(t("No prices reported for this crop in this state today. Try another crop or state."))
    st.stop()

if "district" in df:
    districts = ["All districts"] + sorted(df["district"].dropna().unique().tolist())
else:
    districts = ["All districts"]
prefetch(districts)
district = st.selectbox(t("District"), districts, format_func=lambda d: t(d) if d == "All districts" else auto(d))
if district != "All districts":
    df = df[df["district"] == district]

df = df.sort_values("modal_price", ascending=False).reset_index(drop=True)
best = df.iloc[0]

# translate market / district / variety names for display
extra = df["market"].astype(str).tolist()
if "variety" in df:
    extra += df["variety"].dropna().astype(str).tolist()
if "district" in df:
    extra += df["district"].dropna().astype(str).tolist()
prefetch(extra)

m1, m2, m3 = st.columns(3)
m1.metric(t("Best market today"), auto(str(best["market"])))
m2.metric(t("Best price"), f"₹{best['modal_price']:.0f} / {t('quintal')}")
m3.metric(t("Average across markets"), f"₹{df['modal_price'].mean():.0f} / {t('quintal')}")

df_show = df.copy()
for col_name in ("market", "district", "variety"):
    if col_name in df_show:
        df_show[col_name] = df_show[col_name].map(lambda x: auto(str(x)) if x == x and x is not None else x)

table = df_show.copy()
table[t("₹ per kg")] = (table["modal_price"] / 100).round(1)
table = table.rename(columns={
    "market": t("Market"), "district": t("District"), "variety": t("Variety"), "arrival_date": t("Date"),
    "min_price": f"{t('Min')} ₹/{t('quintal')}", "max_price": f"{t('Max')} ₹/{t('quintal')}",
    "modal_price": f"{t('Common price')} ₹/{t('quintal')}",
})
st.dataframe(table, use_container_width=True, hide_index=True)
st.bar_chart(df_show.set_index("market")["modal_price"])
st.caption(t("1 quintal = 100 kg. Wholesale prices: check the date and confirm at the market before you travel."))

# ---------------- simple earning estimate ----------------
st.subheader("💰 " + t("Estimate your earning"))
p1, p2, p3 = st.columns(3)
market = p1.selectbox(t("Market to sell at"), df["market"].tolist(), format_func=lambda m: auto(str(m)))
qty = p2.number_input(t("Quantity (quintals)"), min_value=0.0, value=10.0, step=1.0)
transport = p3.number_input(t("Transport + other cost (₹, total)"), min_value=0.0, value=0.0, step=100.0)

price = float(df[df["market"] == market].iloc[0]["modal_price"])
gross = price * qty
net = gross - transport
e1, e2 = st.columns(2)
e1.metric(t("Expected sale value"), f"₹{gross:,.0f}")
e2.metric(t("After transport cost"), f"₹{net:,.0f}")