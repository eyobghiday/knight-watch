"""Fetch poster, director, cast, runtime and plot from OMDb (IMDb data) and save docs/data/extra.json.
Free key: https://www.omdbapi.com/apikey.aspx   (1,000 requests/day; 90 titles is fine)
Usage:  OMDB_API_KEY=yourkey python src/enrich.py [--refresh]
Wrong or missing match? Add  "Title as written in the CSV": "tt0103359"  to data/imdb_ids.json and re-run.
Run src/build_data.py first (this reads docs/data/batman.json)."""
import json, os, re, sys, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT, KEY = ROOT / "docs/data/extra.json", os.environ.get("OMDB_API_KEY", "")
TYPE = {"TV Series": "series", "Film": "movie"}

def get(**q):
    q["apikey"] = KEY
    with urllib.request.urlopen("https://www.omdbapi.com/?" + urllib.parse.urlencode(q), timeout=20) as r:
        return json.load(r)

def lookup(t, overrides):
    if t["title"] in overrides: return get(i=overrides[t["title"]], plot="short")
    clean, kind = re.sub(r"\s*\(.*?\)", "", t["title"]).strip(), TYPE.get(t["format"])
    for kw in ({"t": clean, "y": t["year"]}, {"t": clean}):
        if kind: kw["type"] = kind
        r = get(plot="short", **kw)
        if r.get("Response") == "True": return r
    s = get(s=clean, y=t["year"])
    return get(i=s["Search"][0]["imdbID"], plot="short") if s.get("Response") == "True" else None

def main():
    if not KEY: sys.exit("Set OMDB_API_KEY first (free key: https://www.omdbapi.com/apikey.aspx)")
    titles = json.loads((ROOT / "docs/data/batman.json").read_text(encoding="utf-8"))["titles"]
    ov_p = ROOT / "data/imdb_ids.json"; overrides = json.loads(ov_p.read_text(encoding="utf-8")) if ov_p.exists() else {}
    have = {} if "--refresh" in sys.argv or not OUT.exists() else json.loads(OUT.read_text(encoding="utf-8"))
    miss = []
    for t in titles:
        if t["title"] in have: continue
        r = lookup(t, overrides)
        if not r: miss.append(t["title"]); continue
        v = lambda k: None if r.get(k) in (None, "N/A") else r[k]
        have[t["title"]] = {k: v(f) for k, f in dict(poster="Poster", director="Director", cast="Actors", released="Released",
                            runtime="Runtime", rated="Rated", plot="Plot", imdb_id="imdbID").items()}
    OUT.write_text(json.dumps(have, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {OUT} ({len(have)} titles). No match for {len(miss)}: {miss}")

if __name__ == "__main__":
    main()
