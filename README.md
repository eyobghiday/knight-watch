# Knight-Watch
My personal Batman media archive: timeline, character Compass and trait Matrix. 
Check it out here: https://knight-watch.eyobghiday.com

```
data/titles.csv, config.json   inputs (facts + your trait scores)
src/score.py                   scoring, identical to the Excel workbook
src/build_data.py              -> docs/data/batman.json
src/export_xlsx.py             Excel MASTER sheet -> data/titles.csv
src/enrich.py                  poster/director/cast from OMDb -> docs/data/extra.json
docs/                          the website (GitHub Pages: main branch, /docs)
```
Update: `python src/export_xlsx.py Batman_Visual_Database_v2.xlsx` (optional) then `python src/build_data.py`, preview with
`python -m http.server --directory docs`, commit, push.

Watched flags from Excel are published; ticks you make on the site are saved in your browser on top of them. `--hide-watched` removes the flags, `--personal` adds your ratings/notes.

Posters, cast and director (the DOSSIER card): I pulled them from the official IMDB on the fly using api key. 
`OMDB_API_KEY=yourkey python src/enrich.py` and commit docs/data/extra.json. a mismatch data can be fixed manually in data/imdb_ids.json.
Without it the dossier still opens and shows the case-file info.

## Contact
Eyob Ghiday - Feel free to [email](mailto:eyobghiday1@gmail.com) me for any feedback or complaints. 