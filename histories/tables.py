"""Writes the facts as CSV tables, for reading in Excel. Run: python -m histories.tables

The files in data/ventures are the facts. These tables are copies, so never edit them by hand.
"""
import csv
import io
import sys

from .check import CLOSING_TYPES
from .files import ROOT, load

SOMETIMES = ("usd_rate", "usd_rate_from", "lead_note", "valuation_currency_assumed", "may_be_in_a_later_round")  # only some rounds have these


def _cell(value):
    if value is None:
        return ""
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, list):
        return " ; ".join(str(x) for x in value)
    return value


def _csv(rows):
    text = io.StringIO()
    writer = csv.DictWriter(text, list(rows[0]), lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: _cell(v) for k, v in row.items()})
    return text.getvalue()


def tables(data):
    urls = {k: s["url"] for k, s in data["sources"].items()}
    rounds, events = [], []
    for v in data["ventures"]:
        who = {"venture_id": v["id"], "venture": v["name"]}
        for r in v["rounds"]:
            rounds.append({**who, "country": v["country"], "group": v["group"], "industry": v["industry"],
                           **{k: x for k, x in r.items() if k not in ("sources", "human_checked", *SOMETIMES)},
                           **{k: r.get(k) for k in SOMETIMES},
                           "source_urls": [urls[s] for s in r["sources"]], "human_checked": r["human_checked"]})
        for e in v["events"]:
            stops = bool(e["date"]) and e["date"] == v["stopped_on"] and bool(CLOSING_TYPES & set(e["types"]))
            events.append({**who, "id": e["id"], "date": e["date"], "date_precision": e["date_precision"],
                           "is_stop_date": stops, "types": e["types"], "text": e["text"],
                           "source_urls": [urls[s] for s in e["sources"]], "human_checked": e["human_checked"]})
    sources = [{"source_id": k, **{x: s[x] for x in
                ("publisher", "title", "published", "retrieved", "access", "url", "supports")}}
               for k, s in data["sources"].items()]
    return {"rounds.csv": _csv(rounds), "events.csv": _csv(events), "sources.csv": _csv(sources)}


def write(data, root=ROOT):
    folder = root / "data/tables"
    folder.mkdir(parents=True, exist_ok=True)
    for name, text in tables(data).items():
        # The byte order mark is what makes Excel read names such as Matū properly.
        (folder / name).write_text(text, encoding="utf-8-sig", newline="\n")


def out_of_date(data, root=ROOT):
    old = []
    for name, text in tables(data).items():
        path = root / "data/tables" / name
        if not path.exists() or path.read_text(encoding="utf-8-sig") != text:
            old.append(name)
    return old


if __name__ == "__main__":
    write(load())
    print("Wrote data/tables/rounds.csv, events.csv and sources.csv")
    sys.exit(0)
