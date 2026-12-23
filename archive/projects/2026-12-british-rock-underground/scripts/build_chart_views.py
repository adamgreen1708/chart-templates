"""Preflight the curated map without drawing; called by archived render workflow."""
from pathlib import Path
import csv
import runpy
import sys

PROJECT=Path(__file__).resolve().parents[1]
ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/"src"))
from editorial_relationship_tube import prepare_relationship_tube

config=runpy.run_path(str(PROJECT/"config/01_relationship_tube.py"))["CHART_CONFIG"]
with (PROJECT/"data/memberships.csv").open(encoding="utf-8",newline="") as stream:
    rows=list(csv.DictReader(stream))
routes,members,pts,edges=prepare_relationship_tube(rows,config)
assert (len(rows),len(routes),len(members))==(21,9,9)
assert len(members["bluesbreakers"])==6
assert set(members["fleetwood_mac"])=={"Peter Green","Mick Fleetwood","John McVie"}
print(f"Validated {len(rows)} memberships, {len(routes)} routes and {len(members)} stations.")
