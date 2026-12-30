"""Run this ONCE from the src folder:   python build_translations.py

It translates every Remedies text that has no hand-written translation, slowly
(so Google does not block you), and saves everything into auto_translations.json.
After that the app reads the saved file and never needs Google again.
It is safe to stop (Ctrl+C) and run again: it continues where it stopped.
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from deep_translator import GoogleTranslator
from deep_translator.exceptions import TooManyRequests

from remedies import crops_map, get_remedy, parse_label
from remedies_i18n import CROPS, CONDS, STR, DETAIL

CACHE = os.path.join(HERE, "auto_translations.json")
LANGS = ["hi", "or"]
PAUSE = 0.6  # seconds between requests (Google allows about 5 per second)

WEATHERS = [
    None,
    {"temp_c": 30, "humidity": 85},
    {"temp_c": 22, "humidity": 40},
    {"temp_c": 38, "humidity": 30},
    {"temp_c": 32, "humidity": 70},
]


def load_cache():
    try:
        with open(CACHE, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_cache(cache):
    tmp = CACHE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False)
    os.replace(tmp, CACHE)


def collect():
    """Every English text on the Remedies page that still needs a translation."""
    texts = set()
    cmap = crops_map()
    for crop, labels in cmap.items():
        if crop not in CROPS:
            texts.add(crop)
        for label in labels:
            cond = parse_label(label)[1]
            if cond not in CONDS:
                texts.add(cond)
            # severity and weather notes change with the inputs, so try several
            for sev in (None, 10, 30, 70):
                for w in WEATHERS:
                    try:
                        rem = get_remedy(label, sev, w)
                    except Exception:
                        continue
                    for k in ("severity_note", "weather_note"):
                        if rem.get(k):
                            texts.add(rem[k])
            try:
                rem = get_remedy(label, None, None)
            except Exception:
                continue
            if rem.get("healthy"):
                texts.update(rem.get("prevention", []))
            elif label not in DETAIL:
                if rem.get("summary"):
                    texts.add(rem["summary"])
                for k in ("immediate", "organic", "chemical", "prevention"):
                    texts.update(rem.get(k, []))
    return sorted(t for t in texts if t and t.strip() and t not in STR)


def translate_one(translator, text):
    for attempt in range(6):
        try:
            return translator.translate(text)
        except TooManyRequests:
            wait = 60 * (attempt + 1)
            print(f"   Google asked us to slow down. Waiting {wait} seconds...")
            time.sleep(wait)
        except Exception as e:
            print("   skipped one text:", e)
            return None
    return None


def main():
    cache = load_cache()
    texts = collect()
    print(f"{len(texts)} English texts found.")
    for lang in LANGS:
        todo = [t for t in texts if f"{lang}|{t}" not in cache]
        print(f"\n[{lang}] {len(todo)} left to translate")
        translator = GoogleTranslator(source="en", target=lang)
        for i, text in enumerate(todo, 1):
            out = translate_one(translator, text)
            if out:
                cache[f"{lang}|{text}"] = out
            if i % 10 == 0:
                save_cache(cache)
                print(f"   {i}/{len(todo)} done")
            time.sleep(PAUSE)
        save_cache(cache)
    print("\nFinished. Now commit auto_translations.json to GitHub.")


if __name__ == "__main__":
    main()
