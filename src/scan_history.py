"""Saves each scan to data/scan_history.csv so the dashboard can show real results.
Put this file in src/ (next to Home.py and remedies.py)."""
import csv
import datetime
import os
import streamlit as st

MIN_CONFIDENCE = 35   # same minimum the detection page uses
HISTORY_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "scan_history.csv")
FIELDS = ["time", "crop", "disease", "severity", "confidence"]


def _clean(text):
    text = " ".join(text.replace("_", " ").split())
    return text[:1].upper() + text[1:]


def split_label(label):
    """'Tomato___Early_blight' -> ('Tomato', 'Early blight')"""
    crop, _, disease = label.partition("___")
    return _clean(crop), _clean(disease or label)


def save_scan(uploaded_file, label, confidence, severity):
    """Append one row. Saves each uploaded photo only once, even if the page reruns."""
    if confidence < MIN_CONFIDENCE:
        return False
    key = f"{getattr(uploaded_file, 'file_id', None) or uploaded_file.name}-{uploaded_file.size}"
    if st.session_state.get("_last_saved_scan") == key:
        return False
    try:
        crop, disease = split_label(label)
        os.makedirs(os.path.dirname(HISTORY_PATH), exist_ok=True)
        new_file = not os.path.exists(HISTORY_PATH)
        with open(HISTORY_PATH, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new_file:
                w.writerow(FIELDS)
            w.writerow([datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                        crop, disease, round(float(severity), 1), round(float(confidence), 1)])
        st.session_state["_last_saved_scan"] = key
        return True
    except Exception:
        return False   # never break the scan page because of history
