# src/score.py  (scoring, matches the Excel workbook exactly)
import csv
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "titles.csv"
CONFIG_PATH = ROOT / "data" / "config.json"
UNIVERSES_PATH = ROOT / "data" / "universes.json"
OUT_HTML = ROOT / "output" / "index.html"

CHAR_COLS = [
    "Moral Code",
    "Justice vs Vengeance",
    "Stoicism",
    "Patience / Endurance",
    "Mercy / Forgiveness",
    "Sacrifice",
    "Detective",
    "Bruce Wayne / Humanity",
]

SHORT_TRAITS = {
    "Moral Code": "Moral",
    "Justice vs Vengeance": "Justice",
    "Stoicism": "Stoic",
    "Patience / Endurance": "Patience",
    "Mercy / Forgiveness": "Mercy",
    "Sacrifice": "Sacrifice",
    "Detective": "Detective",
    "Bruce Wayne / Humanity": "Humanity",
}

def to_float(val):
    if val is None:
        return None
    s = str(val).strip()
    if s == "" or s.lower() in {"nan", "none", "null"}:
        return None
    try:
        return float(s)
    except ValueError:
        return None

def is_watched(val):
    s = str(val or "").strip().lower()
    return s in {"☑", "yes", "true", "1", "watched", "x", "✓", "✔"}

def compute_combined(row, cfg):
    rw = cfg["rating_weights"]
    cs_map = cfg["cinemascore_map"]
    imdb = to_float(row.get("IMDb /10"))
    rt_c = to_float(row.get("RT Critics %"))
    rt_a = to_float(row.get("RT Audience %"))
    mc = to_float(row.get("Metacritic /100"))
    cs = cs_map.get(str(row.get("CinemaScore") or "").strip())
    candidates = [
        (imdb, rw["imdb"]),
        (rt_c / 10.0 if rt_c is not None else None, rw["rt_critics"]),
        (rt_a / 10.0 if rt_a is not None else None, rw["rt_audience"]),
        (mc / 10.0 if mc is not None else None, rw["metacritic"]),
        (cs, rw["cinemascore"]),
    ]
    num = 0.0
    den = 0.0
    has_public = False
    for score, weight in candidates:
        if score is not None:
            num += score * weight
            den += weight
            has_public = True
    est = to_float(row.get("Estimated /10"))
    if not has_public and est is not None:
        num += est
        den += 1.0
    return round(num / den, 4) if den > 0 else None

def compute_character(row):
    vals = [to_float(row.get(c)) for c in CHAR_COLS]
    nums = [v for v in vals if v is not None]
    return round(sum(nums) / len(nums), 4) if nums else None

def why_ranks_high(combined, character, priority, lbl):
    if priority is None:
        return "Unscored"
    char_eff = character if character is not None else combined
    if combined is not None and combined >= lbl["strong_overall_min_combined"] and char_eff >= lbl["strong_character_fit_min"]:
        return "Strong overall + strong Batman-character fit"
    if combined is not None and combined >= lbl["strong_overall_reception_min"]:
        return "Strong overall reception"
    if char_eff >= lbl["good_character_focus_min"]:
        return "Good Batman-character focus"
    return "Lower-priority / niche entry"

def load_titles(cfg):
    rows = []
    with open(CSV_PATH, encoding="utf-8", newline="") as f:
        for idx, raw in enumerate(csv.DictReader(f), start=1):
            watched = is_watched(raw.get("Watched"))
            combined = compute_combined(raw, cfg)
            character = compute_character(raw)
            if combined is None:
                priority = None
            else:
                char_eff = character if character is not None else combined
                priority = round(
                    combined * cfg["public_quality_weight"]
                    + char_eff * cfg["batman_character_weight"],
                    4,
                )
            your_rating = to_float(raw.get("Your Rating /10"))
            diff = round(your_rating - combined, 2) if (your_rating is not None and combined is not None) else None
            rows.append({
                "id": idx,
                "watched": watched,
                "year": str(raw.get("Year") or "").strip(),
                "title": str(raw.get("Title") or "").strip(),
                "format": str(raw.get("Format") or "").strip(),
                "category": str(raw.get("Category") or "").strip(),
                "role": str(raw.get("Batman Role") or "").strip(),
                "actor": str(raw.get("Actor / Voice") or "").strip(),
                "universe": str(raw.get("Universe / Continuity") or "Standalone").strip() or "Standalone",
                "imdb": to_float(raw.get("IMDb /10")),
                "rt_critics": to_float(raw.get("RT Critics %")),
                "rt_audience": to_float(raw.get("RT Audience %")),
                "metacritic": to_float(raw.get("Metacritic /100")),
                "cinemascore": str(raw.get("CinemaScore") or "").strip(),
                "combined": combined,
                "character": character,
                "priority": priority,
                "your_rating": your_rating,
                "diff": diff,
                "why": why_ranks_high(combined, character, priority, cfg["labels"]),
                "notes": str(raw.get("Notes") or "").strip(),
                "confidence": str(raw.get("Data Confidence") or "").strip(),
                "chars": {SHORT_TRAITS[c]: to_float(raw.get(c)) for c in CHAR_COLS},
            })
    scored = sorted([r for r in rows if r["priority"] is not None], key=lambda x: x["priority"], reverse=True)
    for rank_i, item in enumerate(scored, start=1):
        item["priority_rank"] = rank_i
    for q_i, item in enumerate([r for r in scored if not r["watched"]], start=1):
        item["queue_rank"] = q_i
    return rows
