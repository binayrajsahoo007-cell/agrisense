import pandas as pd
import streamlit as st

from auth import require_login, get_history, clear_history

st.set_page_config(page_title="My History", page_icon="📜", layout="wide")
user = require_login()

st.title("📜 My History")
rows = get_history(user)
if not rows:
    st.info("No history yet.")
else:
    st.dataframe(pd.DataFrame(rows, columns=["Time", "Feature", "Details"]),
                 hide_index=True, width="stretch")
    if st.checkbox("I want to delete my history") and st.button("Delete"):
        clear_history(user)
        st.rerun()
