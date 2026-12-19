"""mandi.py - crop (mandi) price helpers for the AgriSense Crop Prices page.

Put this file in:  src/mandi.py

Live data: Agmarknet daily mandi prices via the free data.gov.in API
(needs a free API key, see README steps). Without a key, or if the service
fails, the page falls back to clearly-labelled SAMPLE prices.
Prices are wholesale prices in Rs per quintal (100 kg).
"""
import datetime
import os

import pandas as pd
import requests

RESOURCE_ID = "9ef84268-d588-465a-a308-a864a43d0070"  # Daily mandi prices (Agmarknet)
API_URL = f"https://api.data.gov.in/resource/{RESOURCE_ID}"

STATES = [
    "Andhra Pradesh", "Assam", "Bihar", "Chhattisgarh", "Gujarat", "Haryana",
    "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Odisha",
    "Punjab", "Rajasthan", "Tamil Nadu", "Telangana", "Uttar Pradesh",
    "Uttarakhand", "West Bengal",
]

# Names follow the commodity names used by Agmarknet
CROPS = [
    "Tomato", "Potato", "Onion", "Paddy(Dhan)(Common)", "Wheat", "Maize",
    "Brinjal", "Cabbage", "Cauliflower", "Green Chilli",
]

# ---- SAMPLE data (prototype only): rough base price per quintal ----
SAMPLE_BASE = {
    "Tomato": 2200, "Potato": 1800, "Onion": 2000, "Paddy(Dhan)(Common)": 2300,
    "Wheat": 2500, "Maize": 2100, "Brinjal": 2500, "Cabbage": 1500,
    "Cauliflower": 2200, "Green Chilli": 4500,
}
SAMPLE_MARKETS = {
    "Odisha": [("Bhubaneswar", "Khordha"), ("Cuttack", "Cuttack"), ("Berhampur", "Ganjam"),
               ("Sambalpur", "Sambalpur"), ("Balasore", "Balasore")],
    "West Bengal": [("Kolkata", "Kolkata"), ("Howrah", "Howrah"), ("Haldia", "Purba Medinipur"),
                    ("Siliguri", "Darjeeling"), ("Burdwan", "Purba Bardhaman")],
}
SAMPLE_OFFSETS = [0.10, 0.04, 0.0, -0.04, -0.08]


def get_api_key():
    """Key from Streamlit secrets or the DATA_GOV_API_KEY environment variable."""
    try:
        import streamlit as st
        key = st.secrets.get("DATA_GOV_API_KEY")
        if key:
            return key
    except Exception:
        pass
    return os.environ.get("DATA_GOV_API_KEY")


def sample_prices(state, commodity):
    markets = SAMPLE_MARKETS.get(state) or [
        (f"{state} Main Mandi", "District 1"), (f"{state} Town Mandi", "District 2"),
        (f"{state} Central Mandi", "District 3"), (f"{state} Local Mandi", "District 4"),
        (f"{state} Regional Mandi", "District 5"),
    ]
    base = SAMPLE_BASE.get(commodity, 2000)
    today = datetime.date.today().strftime("%d/%m/%Y")
    rows = []
    for (market, district), off in zip(markets, SAMPLE_OFFSETS):
        modal = round(base * (1 + off) / 10) * 10
        rows.append({
            "market": market, "district": district, "variety": "Local",
            "arrival_date": today,
            "min_price": modal - 150, "max_price": modal + 200, "modal_price": modal,
        })
    return pd.DataFrame(rows)


def fetch_live(state, commodity, key):
    """Live mandi prices for a state + commodity. Raises on failure."""
    r = requests.get(API_URL, timeout=20, params={
        "api-key": key, "format": "json", "limit": 300,
        "filters[state.keyword]": state, "filters[commodity]": commodity,
    })
    r.raise_for_status()
    records = r.json().get("records", [])
    if not records:
        return pd.DataFrame()
    df = pd.DataFrame(records)
    # field names can differ slightly in capitalisation, so normalise them
    df.columns = [c.lower() for c in df.columns]
    for c in ["min_price", "max_price", "modal_price"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.dropna(subset=["modal_price"])
    keep = ["market", "district", "variety", "arrival_date", "min_price", "max_price", "modal_price"]
    return df[[c for c in keep if c in df.columns]]


def get_prices(state, commodity):
    """Returns (DataFrame, source, note). source is 'live' or 'sample'."""
    key = get_api_key()
    if not key:
        return sample_prices(state, commodity), "sample", "No API key set."
    try:
        df = fetch_live(state, commodity, key)
        return df, "live", ""
    except Exception as e:
        return sample_prices(state, commodity), "sample", f"Live service failed ({e})."
