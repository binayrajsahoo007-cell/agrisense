import os, sys
import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import salvage_data as D

st.set_page_config(page_title="Salvage", page_icon="♻️", layout="wide")
from theme import apply_theme
from i18n import t, auto, prefetch, language_selector
from auth import require_login
apply_theme()
language_selector()
require_login()

def prep(options):
    """Translate all texts of a list of options in one go (faster the first time)."""
    texts = []
    for o in options:
        for k in ("name", "yield", "shelf", "equipment", "note"):
            if o.get(k):
                texts.append(str(o[k]))
        texts += [str(s) for s in o.get("steps", [])]
    prefetch(texts)


st.title("♻️ " + t("Salvage Engine"))
st.caption(t("Turn damaged produce into value instead of throwing it away."))

crops = list(D.PROCESSING.keys()) + ["Other"]
prefetch(crops)
c1, c2, c3 = st.columns(3)
crop = c1.selectbox(t("Crop"), crops, format_func=auto, key="sal_crop")
damage = c2.slider(t("Damage (%)"), 0, 100, int(st.session_state.get("severity_pct", 20)), key="sal_damage")
qty = c3.number_input(t("Quantity (kg)"), min_value=0.0, value=10.0, step=1.0, key="sal_qty")

mould = st.checkbox(t("The produce has visible mould, rot or a bad smell"), key="sal_mould")
sprayed = st.checkbox(t("I sprayed a pesticide/fungicide recently"), key="sal_sprayed")
wait_left = 0
if sprayed:
    a, b = st.columns(2)
    days_since = a.number_input(t("Days since last spray"), 0, 60, 0, key="sal_days_since")
    wait_days = b.number_input(t("Waiting period on the product label (days)"), 0, 60, 7, key="sal_wait_days")
    wait_left = max(0, wait_days - days_since)

st.markdown("---")

if sprayed and wait_left > 0:
    st.error(t("⚠️ Do not sell or eat this produce for {n} more day(s). "
               "Wait until the label's waiting period is over. "
               "Until then, only the non-food options below are safe.", n=wait_left))

# ---- decide tier ----
if mould or damage > D.MEDIUM_MAX:
    tier = "high"
elif damage > D.LOW_MAX:
    tier = "medium"
else:
    tier = "low"

if mould and damage <= D.MEDIUM_MAX:
    st.warning(t("Mouldy or rotten produce should never be eaten or processed into food, "
                 "because moulds can leave toxins that cooking doesn't remove."))

food_blocked = sprayed and wait_left > 0

if tier == "low" and not food_blocked:
    st.success(t("🟢 Light damage: sell it fast or trim it"))
    st.write(auto(D.SELL_TIPS.get(crop, D.DEFAULT_SELL_TIP)))
    st.write(t("Cut away the affected parts before use or sale. If you have extra, you can also process it (below)."))
    show_processing = True
elif tier == "medium" and not food_blocked:
    st.info(t("🟡 Moderate damage: process it"))
    show_processing = True
else:
    if tier == "high":
        st.error(t("🔴 Heavy damage or spoilage: not for food"))
    show_processing = False

if show_processing and not food_blocked:
    st.subheader(t("Processing options"))
    options = D.PROCESSING.get(crop, D.DEFAULT_PROCESSING)
    prep(options)
    for o in options:
        name = auto(o["name"])
        with st.expander(f"🍅 {name}" if crop == "Tomato" else name, expanded=(tier == "medium")):
            st.write(f"**{t('Approx. yield')}:** {auto(o['yield'])}")
            if qty and "g per kg" in o["yield"]:
                st.caption(t("For {q} kg input, scale accordingly (rough guide).", q=f"{qty:g}"))
            st.write(f"**{t('Shelf life')}:** {auto(o['shelf'])}")
            st.write(f"**{t('You need')}:** {auto(o['equipment'])}")
            for i, s in enumerate(o["steps"], 1):
                st.write(f"{i}. {auto(s)}")
            st.caption(t("Always cut away every damaged part first. Yields are approximate."))

if tier == "high" or food_blocked or damage > D.LOW_MAX:
    st.subheader(t("Non-food options (waste to value)"))
    prep(D.WASTE_OPTIONS)
    for o in D.WASTE_OPTIONS:
        with st.expander(auto(o["name"]), expanded=(tier == "high")):
            for i, s in enumerate(o["steps"], 1):
                st.write(f"{i}. {auto(s)}")
            st.caption(auto(o["note"]))