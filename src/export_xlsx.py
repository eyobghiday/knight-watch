"""Excel -> data/titles.csv (input columns only; the scores are recomputed by score.py).
Usage: python src/export_xlsx.py Batman_Visual_Database_v2.xlsx"""
import csv, datetime as dt, sys
from pathlib import Path
import openpyxl

CSV = Path(__file__).resolve().parents[1] / "data/titles.csv"
cols = next(csv.reader(CSV.open(encoding="utf-8")))
ws = openpyxl.load_workbook(sys.argv[1], data_only=True)["MASTER"]
idx = {c.value: i for i, c in enumerate(ws[1])}
missing = [c for c in cols if c not in idx]
if missing: sys.exit(f"Columns missing in MASTER: {missing}")
def cell(v):
    if v is None: return ""
    return v.date().isoformat() if isinstance(v, dt.datetime) else v
with CSV.open("w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow(cols)
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[idx["Title"]]: w.writerow([cell(row[idx[c]]) for c in cols])
print("Wrote", CSV)
