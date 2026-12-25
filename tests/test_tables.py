import csv

from histories import tables
from histories.files import ROOT, load


def test_tables_match_the_facts():
    assert tables.out_of_date(load()) == [], "run: python -m histories.tables"


def test_tables_open_in_excel_with_names_intact():
    raw = (ROOT / "data/tables/rounds.csv").read_bytes()
    assert raw.startswith(b"\xef\xbb\xbf")
    with open(ROOT / "data/tables/rounds.csv", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == sum(len(v["rounds"]) for v in load()["ventures"])
    assert {r["human_checked"] for r in rows} <= {"yes", "no"}
