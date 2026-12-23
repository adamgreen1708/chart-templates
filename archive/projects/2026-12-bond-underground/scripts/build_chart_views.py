"""Validate selected co-credits and schematic geometry without drawing."""
from pathlib import Path
import csv
import runpy
import sys

PROJECT = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "src"))
from editorial_relationship_tube import prepare_relationship_tube

config = runpy.run_path(str(PROJECT / "config/01_relationship_tube.py"))["CHART_CONFIG"]
with (PROJECT / "data/film_credits.csv").open(encoding="utf-8", newline="") as stream:
    rows = list(csv.DictReader(stream))
routes, members, pts, edges = prepare_relationship_tube(rows, config)
assert (len(rows), len(routes), len(members), len(edges)) == (26, 9, 10, 13)
metadata = {}
for row in rows:
    station = row["film_id"]
    value = (row["film_title"], int(row["release_year"]))
    assert metadata.setdefault(station, value) == value
for stops in routes.values():
    years = [metadata[station][1] for _, station in stops]
    assert years == sorted(years)
seen = {next(iter(members))}
while True:
    prior = seen.copy()
    for a, b in edges:
        if a in seen or b in seen:
            seen.update((a, b))
    if seen == prior:
        break
assert seen == set(members)
assert len(edges) - len(members) + 1 == 4
assert members["musketeers"] == {"Mads Mikkelsen", "Christoph Waltz"}
assert members["goblet"] == {"Robbie Coltrane", "Ralph Fiennes"}
assert members["compass"] == {"Christopher Lee", "Eva Green", "Daniel Craig"}
print(f"Validated {len(rows)} selected credits, {len(routes)} routes, {len(members)} stations, {len(edges)} edges, and 4 independent cycles.")
