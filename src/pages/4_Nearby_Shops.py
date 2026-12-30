import sys
from pathlib import Path
from urllib.parse import quote_plus

import streamlit as st

sys.path.append(str(Path(__file__).resolve().parent.parent))

st.set_page_config(page_title="Nearby Shops | AgriSense", page_icon="🏪", layout="wide")
from theme import apply_theme
from i18n import language_picker, register, t, auto, prefetch
from auth import require_login
apply_theme()

language_picker()
require_login()
from shops import find_shops, geocode, load_prices, price_at

# (English, Hindi, Odia). Any text not listed here is translated automatically.
_T = [
    ("Nearby agri shops", "नज़दीकी कृषि दुकानें", "ପାଖ କୃଷି ଦୋକାନ"),
    ("Products recommended for your detected condition", "आपकी पहचानी गई समस्या के लिए सुझाए गए उत्पाद", "ଚିହ୍ନଟ ସମସ୍ୟା ପାଇଁ ସୁପାରିଶ ଉତ୍ପାଦ"),
    ("No detection linked. Pick a product manually.", "कोई जांच जुड़ी नहीं है। उत्पाद खुद चुनें।", "କୌଣସି ଚିହ୍ନଟ ଯୋଡ଼ା ହୋଇନାହିଁ। ଉତ୍ପାଦ ନିଜେ ବାଛନ୍ତୁ।"),
    ("Recommended product", "सुझाया गया उत्पाद", "ସୁପାରିଶ ଉତ୍ପାଦ"),
    ("Approx. price", "अनुमानित कीमत", "ଆନୁମାନିକ ମୂଲ୍ୟ"),
    ("per", "प्रति", "ପ୍ରତି"),
    ("estimate, check with the shop", "अनुमान, दुकान से पुष्टि करें", "ଅନୁମାନ, ଦୋକାନରେ ନିଶ୍ଚିତ କରନ୍ତୁ"),
    ("Your town or PIN code", "आपका शहर या पिन कोड", "ଆପଣଙ୍କ ସହର କିମ୍ବା ପିନ୍ କୋଡ୍"),
    ("Search radius (km)", "खोज की दूरी (किमी)", "ଖୋଜିବା ଦୂରତା (କିମି)"),
    ("Search agri shops on Google Maps", "गूगल मैप्स पर कृषि दुकानें खोजें", "ଗୁଗଲ ମ୍ୟାପରେ କୃଷି ଦୋକାନ ଖୋଜନ୍ତୁ"),
    ("Find shops", "दुकानें खोजें", "ଦୋକାନ ଖୋଜନ୍ତୁ"),
    ("Shops found", "दुकानें मिलीं", "ଦୋକାନ ମିଳିଲା"),
    ("Shop", "दुकान", "ଦୋକାନ"),
    ("Distance (km)", "दूरी (किमी)", "ଦୂରତା (କିମି)"),
    ("Phone", "फ़ोन", "ଫୋନ"),
    ("Address", "पता", "ଠିକଣା"),
    ("Price", "कीमत", "ମୂଲ୍ୟ"),
    ("approx.", "लगभग", "ଆନୁମାନିକ"),
    ("Not listed", "उपलब्ध नहीं", "ଉପଲବ୍ଧ ନାହିଁ"),
]
register({"hi": {r[0]: r[1] for r in _T}, "or": {r[0]: r[2] for r in _T}})

st.title("🏪 " + t("Nearby agri shops"))

prices = load_prices()
chemicals = st.session_state.get("remedy_for_shops", [])

matched = prices[prices["product"].apply(
    lambda p: any(p.lower() in c.lower() for c in chemicals)
)]

if not matched.empty:
    st.success(t("Products recommended for your detected condition"))
    options = matched
else:
    st.info(t("No detection linked. Pick a product manually."))
    options = prices

prefetch(list(options["product"]))
product = st.selectbox(t("Recommended product"), options["product"], format_func=auto)
row = prices[prices["product"] == product].iloc[0]
st.info(f"{t('Approx. price')}: ₹{row['price_inr']} {t('per')} {auto(str(row['unit']))} ({t('estimate, check with the shop')})")

place = st.text_input(t("Your town or PIN code"), st.session_state.get("place", "Bhubaneswar"))
radius = st.slider(t("Search radius (km)"), 5, 50, 15)

maps_url = "https://www.google.com/maps/search/" + quote_plus(f"pesticide fertilizer shop near {place}")
st.link_button("🗺️ " + t("Search agri shops on Google Maps"), maps_url)

if st.button(t("Find shops")):
    st.session_state.pop("shop_results", None)
    with st.spinner("..."):
        try:
            loc = geocode(place)
            if loc is None:
                st.error(t("Couldn't find that place. Try a nearby town or PIN code."))
            else:
                st.session_state["shop_results"] = find_shops(loc[0], loc[1], radius)
        except Exception:
            st.error(t("The free map service is busy right now, so the in-app map could not load. "
                       "Please click the Google Maps button above to see nearby shops, or try again in a minute."))

shops = st.session_state.get("shop_results")
if shops is not None:
    if shops.empty:
        st.warning(t("No shops found in the free map data. Try a bigger radius, or use the Google Maps button above."))
    else:
        st.success(f"{t('Shops found')}: {len(shops)}")
        st.map(shops[["lat", "lon"]])

        table = shops.copy()
        price_col = f"{t('Price')}: {auto(product)}"
        table[price_col] = table["name"].apply(
            lambda n: price_at(n, product).replace("(approx)", f"({t('approx.')})"))
        for c in ("phone", "address"):
            table[c] = table[c].replace("Not listed", t("Not listed"))
        table = table.rename(columns={"name": t("Shop"), "distance_km": t("Distance (km)"),
                                      "phone": t("Phone"), "address": t("Address")})
        st.dataframe(table[[t("Shop"), t("Distance (km)"), price_col, t("Phone"), t("Address")]],
                     use_container_width=True, hide_index=True)
        st.caption(t("Shop locations come from OpenStreetMap. Prices are approximate - confirm with the shop."))