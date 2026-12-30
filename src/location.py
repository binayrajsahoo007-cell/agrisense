import streamlit as st
from streamlit_js_eval import get_geolocation

def get_live_coords():
    data = get_geolocation()  # empty until the browser replies
    if data and "coords" in data:
        c = data["coords"]
        st.session_state["coords"] = (c["latitude"], c["longitude"])
    return st.session_state.get("coords")