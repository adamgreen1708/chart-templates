"""Validate the frozen US/Canada releases and build deterministic chart fields."""
import csv
from datetime import date
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
INTS = ("installment", "opening_weekend_usd", "domestic_total_usd",
        "opening_theatres", "maximum_theatres")
DERIVED = ("opening_share", "after_opening_usd", "after_opening_millions",
           "opening_share_label", "after_opening_label")

with (DATA / "scream_domestic_releases.csv").open(newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    fields = list(reader.fieldnames or [])
    rows = list(reader)
for r in rows:
    for k in INTS:
        r[k] = int(r[k])
    date.fromisoformat(r["release_date_us"])
    opening, total = r["opening_weekend_usd"], r["domestic_total_usd"]
    if not 0 < opening < total or not 0 < r["opening_theatres"] <= r["maximum_theatres"]:
        raise ValueError(f"Impossible release data: {r}")
    share, after = opening / total, total - opening
    r.update(opening_share=f"{share:.12f}", after_opening_usd=after,
             after_opening_millions=f"{after / 1_000_000:.6f}",
             opening_share_label=f"{share:.1%}", after_opening_label=f"${after / 1_000_000:.1f}m")
if [r["installment"] for r in rows] != list(range(1, 8)):
    raise ValueError("Expected seven main releases in order")
dates = [r["release_date_us"] for r in rows]
if dates != sorted(set(dates)) or len({r["film"] for r in rows}) != 7:
    raise ValueError("Expected unique films and chronological US dates")
with (DATA / "scream_chart_view.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fields + list(DERIVED), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
