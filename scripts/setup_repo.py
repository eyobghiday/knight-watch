import pandas as pd, json, os

xls = pd.ExcelFile("Batman_Visual_Database_V2.xlsx")
print("Sheets:", xls.sheet_names)

for s in ["UNIVERSES", "WATCH PRIORITY", "SETTINGS"]:
    df = pd.read_excel("Batman_Visual_Database_V2.xlsx", sheet_name=s)
    print(f"\n--- {s} ---")
    print(df.to_string())

print("\nCurrent knight-watch/data/titles.csv columns:")
tdf = pd.read_csv("../data/titles.csv")
print(list(tdf.columns), "rows:", len(tdf))

