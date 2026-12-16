"""data/titles.csv + config.json -> docs/data/batman.json (what the website loads).
Watched flags are published by default (--hide-watched removes them); your ratings and notes only with --personal."""
import argparse, json
from pathlib import Path
import score

ROOT = Path(__file__).resolve().parents[1]
KEEP = ("id title year format category role actor universe imdb rt_critics rt_audience metacritic "
        "cinemascore combined character priority priority_rank why confidence").split()

def family(u):
    if u in ("Columbia serial", "Batman '66"): return "Classic"
    if u in ("Burton/Schumacher", "Nolan", "Reeves", "DCEU", "DCEU/Multiverse"): return "Live-action films"
    return u if u in ("DCAU", "DCAMU", "Tomorrowverse", "LEGO") else "Other"

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--personal", action="store_true"); ap.add_argument("--hide-watched", action="store_true")
    a = ap.parse_args()
    cfg = json.loads((ROOT / "data/config.json").read_text(encoding="utf-8"))
    out = []
    for r in score.load_titles(cfg):
        d = {k: r.get(k) for k in KEEP}
        d["family"], d["traits"] = family(r["universe"]), r["chars"]
        if not a.hide_watched: d["watched"] = r["watched"]
        if a.personal: d.update(your_rating=r["your_rating"], notes=r["notes"])
        out.append(d)
    p = ROOT / "docs/data/batman.json"; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"titles": out, "weights": [cfg["public_quality_weight"], cfg["batman_character_weight"]]},
                            ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {p} ({len(out)} titles, watched={'no' if a.hide_watched else 'yes'}, personal={'yes' if a.personal else 'no'})")

if __name__ == "__main__":
    main()
