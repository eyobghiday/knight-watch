# Knight-Watch
Batman media archive: timeline, character Compass and trait Matrix. Live: https://knight-watch.eyobghiday.com

```
data/titles.csv, config.json   inputs (facts + your trait scores)
src/score.py                   scoring, identical to the Excel workbook
src/build_data.py              -> docs/data/batman.json
src/export_xlsx.py             Excel MASTER sheet -> data/titles.csv
docs/                          the website (GitHub Pages: main branch, /docs)
```
Update: `python src/export_xlsx.py Batman_Visual_Database_v2.xlsx` (optional) then `python src/build_data.py`, preview with
`python -m http.server --directory docs`, commit, push.

Watched ticks are saved in the browser (localStorage). `build_data.py --personal` also publishes watched/ratings/notes.
Note: export_xlsx.py overwrites the Watched column with what is in Excel.
