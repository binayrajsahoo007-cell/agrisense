"""shops.py - helper functions for the AgriSense Nearby Shops page.

Put this file in:  src/shops.py

Shop locations are REAL (OpenStreetMap, free, no API key).
Prices are approximate sample values - edit PRICES with real market prices.
"""
import math
import time

import pandas as pd
import requests

HEADERS = {"User-Agent": "AgriSense-student-project/1.0"}

# Product names are short on purpose so they match the text of the chemical
# advice in remedies.py (the page checks: product name inside advice line).
PRICES = [
    {"product": "Mancozeb",           "price_inr": 300, "unit": "500 g"},
    {"product": "Copper Oxychloride", "price_inr": 340, "unit": "500 g"},
    {"product": "Chlorothalonil",     "price_inr": 420, "unit": "500 g"},
    {"product": "Metalaxyl",          "price_inr": 500, "unit": "500 g"},
    {"product": "Carbendazim",        "price_inr": 250, "unit": "250 g"},
    {"product": "Neem Oil",           "price_inr": 450, "unit": "1 L"},
]

# Optional exact prices you collect by visiting/calling a shop, e.g.
# SHOP_PRICES = {"Kisan Agro Centre": {"Mancozeb": 280}}
SHOP_PRICES = {}

OVERPASS_URLS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
]
_CACHE = {}  # remembers recent searches so the server is not hit again


def load_prices():
    """Price table with columns: product, price_inr, unit."""
    return pd.DataFrame(PRICES)


def price_at(shop_name, product):
    """Exact price if known for this shop, else the approximate table price."""
    exact = SHOP_PRICES.get(shop_name, {}).get(product)
    if exact:
        return f"₹{exact}"
    row = load_prices().query("product == @product")
    if row.empty:
        return "N/A"
    return f"₹{row.iloc[0]['price_inr']} (approx)"


def geocode(place):
    """Town name or PIN code -> (lat, lon), or None if not found."""
    r = requests.get(
        "https://nominatim.openstreetmap.org/search",
        params={"q": place, "format": "json", "limit": 1, "countrycodes": "in"},
        headers=HEADERS,
        timeout=15,
    )
    r.raise_for_status()
    data = r.json()
    if not data:
        return None
    return float(data[0]["lat"]), float(data[0]["lon"])


def _distance_km(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(a))


def _overpass(query):
    """Try each map server in turn until one answers."""
    last = ""
    for url in OVERPASS_URLS:
        try:
            resp = requests.post(url, data={"data": query}, headers=HEADERS, timeout=40)
            if resp.status_code == 200:
                return resp.json()
            last = f"{resp.status_code} from {url}"
        except Exception as e:
            last = str(e)
        time.sleep(1)
    raise RuntimeError(f"All map servers are busy ({last}). Please try again in a minute.")


def find_shops(lat, lon, radius_km=15):
    """Agri shops near (lat, lon). Returns a DataFrame sorted by distance with
    columns: name, distance_km, phone, address, lat, lon."""
    key = (round(lat, 2), round(lon, 2), radius_km)
    cached = _CACHE.get(key)
    if cached and time.time() - cached[0] < 3600:
        return cached[1].copy()

    r = int(radius_km * 1000)
    tags = "agrarian|garden_centre|farm|pesticide"
    query = f"""
    [out:json][timeout:25];
    (
      node["shop"~"{tags}"](around:{r},{lat},{lon});
      way["shop"~"{tags}"](around:{r},{lat},{lon});
    );
    out center tags;
    """
    data = _overpass(query)

    rows = []
    for el in data.get("elements", []):
        t = el.get("tags", {})
        s_lat = el.get("lat") or el.get("center", {}).get("lat")
        s_lon = el.get("lon") or el.get("center", {}).get("lon")
        if s_lat is None or s_lon is None:
            continue
        address = ", ".join(
            x for x in [t.get("addr:street"), t.get("addr:city") or t.get("addr:suburb")] if x
        )
        rows.append({
            "name": t.get("name", "Unnamed agri shop"),
            "distance_km": round(_distance_km(lat, lon, s_lat, s_lon), 1),
            "phone": t.get("phone") or t.get("contact:phone") or "Not listed",
            "address": address or "Not listed",
            "lat": s_lat,
            "lon": s_lon,
        })

    cols = ["name", "distance_km", "phone", "address", "lat", "lon"]
    if not rows:
        df = pd.DataFrame(columns=cols)
    else:
        df = pd.DataFrame(rows, columns=cols).sort_values("distance_km").reset_index(drop=True)
    _CACHE[key] = (time.time(), df)
    return df.copy()
