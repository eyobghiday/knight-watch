"""data/titles.csv + config.json -> docs/data/batman.json (what the website loads).
Personal fields (watched, your rating, notes) are left out unless you pass --personal."""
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
    ap = argparse.ArgumentParser(); ap.add_argument("--personal", action="store_true")
    a = ap.parse_args()
    cfg = json.loads((ROOT / "data/config.json").read_text(encoding="utf-8"))
    out = []
    for r in score.load_titles(cfg):
        d = {k: r.get(k) for k in KEEP}
        d["family"], d["traits"] = family(r["universe"]), r["chars"]
        if a.personal: d.update(watched=r["watched"], your_rating=r["your_rating"], notes=r["notes"])
        out.append(d)
    p = ROOT / "docs/data/batman.json"; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"titles": out, "weights": [cfg["public_quality_weight"], cfg["batman_character_weight"]]},
                            ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {p} ({len(out)} titles, personal={'yes' if a.personal else 'no'})")

if __name__ == "__main__":
    main()
