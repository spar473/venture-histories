"""The data check. Run: python -m histories.check

Every rule returns plain sentences saying what is wrong and where. No sentences means it passed.
"""
import re
import sys

from jsonschema import Draft202012Validator

from . import dates
from .calculate import STAGES, stage
from .files import ROOT, BadFile, load, read_json
from .investors import clear_lead, investor_id, names_in

# Events that end a venture's history here, as opposed to news about it. A person checks every one of them before
# the site goes public.
CLOSING_TYPES = {"closure", "receivership", "administration", "liquidation", "sale"}
# The furthest series a venture in each group may have raised, and the least it must have.
SERIES = {"series-c-plus": ("C", "Z"), "growing": ("A", "B"), "seeded-2024-26": ("", ""), "no-series-found": ("", "")}
NEW_SEEDS = "2024"  # a venture whose latest round is a seed from this year on goes with the new seeds
FURTHEST_FROM_RATE = 0.2  # a US dollar value or a day's rate further than this from the yearly rate is probably a slip


def problems(data, root=ROOT):
    out = []
    out += _schema(data, root)
    if out:
        return out  # the rules below rely on every field being there
    out += _collection(data)
    out += _sources(data)
    seen = set()
    for venture in data["ventures"]:
        out += _venture(venture, data)
        for fact in venture["rounds"] + venture["events"]:
            if fact["id"] in seen:
                out.append(f"{fact['id']}: this id is used twice")
            seen.add(fact["id"])
    return out + _investors(data)


def _schema(data, root):
    out = []
    other_rules = Draft202012Validator(read_json(root / "schema/other-files.schema.json"))
    out += [f"{_where(error)}{error.message}" for error in other_rules.iter_errors(data)]
    venture_rules = Draft202012Validator(read_json(root / "schema/venture.schema.json"))
    source_rules = Draft202012Validator(read_json(root / "schema/sources.schema.json"))
    for venture in data["ventures"]:
        for error in venture_rules.iter_errors(venture):
            out.append(f"{venture.get('id', '?')}: {_where(error)}{error.message}")
    for error in source_rules.iter_errors(data["sources"]):
        out.append(f"sources: {_where(error)}{error.message}")
    return out


def _where(error):
    path = " > ".join(str(x) for x in error.absolute_path)
    return path + ": " if path else ""


def _collection(data):
    out = []
    order = data["collection"]["venture_order"]
    ids = [v["id"] for v in data["ventures"]]
    if sorted(order) != sorted(ids):
        out.append("collection: venture_order does not list exactly the ventures in data/ventures")
    for name, venture in zip(data.get("file_names", ids), data["ventures"]):
        if name != venture["id"]:
            out.append(f"{venture['id']}: its file is called {name}.json")
    if dates.precision(data["facts_as_of"]) != "day":
        out.append("facts_as_of: not a full date")
    out += [f"{v['id']}: facts_as_of is not a full date" for v in data["ventures"]
            if "facts_as_of" in v and dates.precision(v["facts_as_of"]) != "day"]
    if len(set(data["industries"])) != len(data["industries"]):
        out.append("industries: an industry is listed twice")
    placed = [i for area in data["areas"] for i in area["industries"]]
    out += [f"areas: '{i}' must be in exactly one area" for i in data["industries"] if placed.count(i) != 1]
    return out


def _sources(data):
    out = []
    latest = max([data["facts_as_of"], *(v["facts_as_of"] for v in data["ventures"] if "facts_as_of" in v)])
    for key, source in data["sources"].items():
        if key != source["id"]:
            out.append(f"source {key}: its id says {source['id']}")
        if source["published"] is not None and not dates.precision(source["published"]):
            out.append(f"source {key}: published date '{source['published']}' is badly formed")
        if dates.precision(source["retrieved"]) != "day":
            out.append(f"source {key}: retrieved date '{source['retrieved']}' is not a full date")
        elif source["retrieved"] > latest:
            out.append(f"source {key}: was retrieved after the facts-as-of date")
        elif source["published"] and _later(source["published"], source["retrieved"]):
            out.append(f"source {key}: was published after it was retrieved")
    return out


def _investors(data):
    """Each investor needs a link of its own."""
    joined, out, links = data["investor_names"], [], {}
    for spelling, name in joined.items():
        if name in joined:
            out.append(f"investor_names: '{spelling}' is shown as '{name}', which is itself listed as another spelling")
    leads = [clear_lead(r) for v in data["ventures"] for r in v["rounds"] if clear_lead(r)]
    for name in sorted({joined.get(n, n) for lead in leads for n in names_in(lead)}):
        links.setdefault(investor_id(name), []).append(name)
    for link, names in links.items():
        if not link:
            out += [f"investors: '{name}' has no letter from a to z or number to make a link from" for name in names]
        elif len(names) > 1:
            out.append(f"investors: {' and '.join(repr(n) for n in names)} would share the link '{link}'. In "
                       "data/investor_names.json, join them if they are one investor, or give one a clearer name")
    return out


def _later(date, other):
    """Whether a date is after another, going only by the parts known for both."""
    known = min(len(date), len(other))
    return date[:known] > other[:known]


def _venture(v, data):
    name, out = v["id"], []
    groups = {g["id"] for g in data["collection"]["groups"]}
    if v["group"] not in groups:
        out.append(f"{name}: group '{v['group']}' is not in the list")
    if v["industry"] not in data["industries"]:
        out.append(f"{name}: industry '{v['industry']}' is not in the list")
    if v["founded"] is not None and not v["founded_sources"]:
        out.append(f"{name}: founding year has no source")
    if v["founded"] and _later(str(v["founded"]), v["rounds"][0]["date"]):
        out.append(f"{name}: was founded after its first round")
    if re.search(r" and |, then ", v["city"]) and not v.get("place"):
        out.append(f"{name}: is in more than one city, so it needs a 'place'")
    for source in v["founded_sources"]:
        if source not in data["sources"]:
            out.append(f"{name}: founding year uses source '{source}', which does not exist")
    for field, source in (("ai_source", v.get("ai_source")), ("overseas", v.get("overseas", {}).get("source"))):
        if source is not None and not _supports(source, v, data):
            out.append(f"{name}: {field} uses source '{source}', which does not exist or is not listed as supporting {v['name']}")
    for fact in v["rounds"] + v["events"]:
        out += _fact(fact, v, data)
    seen = set()
    for r in v["rounds"]:
        out += _money(r, data["currency_rates"])
        out += _round(r)
        same = (r["date"], r["label"], r["amount_m"])
        if same in seen:
            out.append(f"{r['id']}: the same round is listed twice")
        seen.add(same)
    if v["group"] in SERIES:
        least, most = SERIES[v["group"]]
        letters = [m[1] for r in v["rounds"] if (m := re.match(r"Series ([A-Z])\b", r["label"]))]
        if not least <= max(letters, default="") <= most:
            allowed = "no lettered series" if not most else f"a latest series from {least} to {most}"
            out.append(f"{name}: its rounds don't fit the group '{v['group']}', which needs {allowed}")
    last = v["rounds"][-1]
    if v["group"] == "no-series-found" and stage(last["label"]) in ("Seed", "Pre-seed") and last["date"] >= NEW_SEEDS:
        out.append(f"{name}: its latest round is a seed from {last['date'][:4]}, so it belongs with the new seeds")
    out += _order(name, "rounds", v["rounds"])
    out += _order(name, "events", v["events"])
    out += _stopped(v)
    needs_minimum = v["early_rounds_missing"] or any(r["usd_m"] is None for r in v["rounds"])
    if needs_minimum and not v["total_is_minimum"]:
        out.append(f"{name}: a round, an amount or its currency is missing, so total_is_minimum must be true")
    return out


def _supports(source, v, data):
    return source in data["sources"] and any(x.split(":")[0] == v["name"] for x in data["sources"][source]["supports"])


def _fact(fact, v, data):
    out = []
    kind = "r" if "label" in fact else "e"
    if not re.fullmatch(rf"{re.escape(v['id'])}-{kind}\d+", fact["id"]):
        out.append(f"{fact['id']}: an id here must look like {v['id']}-{kind}1")
    for source in fact["sources"]:
        if source not in data["sources"]:
            out.append(f"{fact['id']}: source '{source}' does not exist")
        elif not _supports(source, v, data):
            out.append(f"{fact['id']}: source '{source}' is not listed as supporting {v['name']}")
    if fact["date"] is None:
        if fact["date_precision"] != "unknown":
            out.append(f"{fact['id']}: has no date, so date_precision must be 'unknown'")
        return out
    found = dates.precision(fact["date"])
    if found is None:
        out.append(f"{fact['id']}: date '{fact['date']}' is badly formed")
    elif found != fact["date_precision"]:
        out.append(f"{fact['id']}: date '{fact['date']}' is a {found}, not a {fact['date_precision']}")
    elif _later(fact["date"], v.get("facts_as_of") or data["facts_as_of"]):
        out.append(f"{fact['id']}: date '{fact['date']}' is after the facts-as-of date")
    return out


def _round(r):
    out = []
    if any(r["label"].startswith(s) and stage(r["label"]) != s for s in STAGES):
        out.append(f"{r['id']}: label '{r['label']}' can't be matched to a stage, so it would be left out of the "
                   "time between rounds")
    if not r["counts_in_total"] and not r["note"]:
        out.append(f"{r['id']}: is not counted in the total, so it needs a note saying why")
    if r.get("may_be_in_a_later_round") and not (r["counts_in_total"] and r["amount_m"]):
        out.append(f"{r['id']}: may_be_in_a_later_round only makes sense for an amount that is counted")
    if r.get("lead_note") and not r["lead"]:
        out.append(f"{r['id']}: has a lead_note but no lead")
    if r.get("valuation_currency_assumed") and not r["valuation_m"]:
        out.append(f"{r['id']}: has no valuation, so there is no currency to assume")
    if r["valuation_is_minimum"] and not r["valuation_m"]:
        out.append(f"{r['id']}: valuation_is_minimum is true, but there is no valuation")
    return out


def _money(r, rates):
    """An amount, its currency and its US dollar value are all known or all unknown.

    US dollars come from a report if one gave them. If not, they are converted at the central bank's rate for the day
    of the round, or at the year's average when the day isn't known. A report that prints only $ doesn't say which
    dollars, so that amount has no US dollar value at all.
    """
    if r["currency"] == "not stated":
        if r["amount_m"] is None or any(r.get(k) is not None for k in ("usd_m", "usd_basis", "usd_rate", "usd_rate_from")):
            return [f"{r['id']}: its currency is not stated, so it needs an amount and can't have a US dollar value"]
        return [] if (r["valuation_m"] is None) == (r["valuation_currency"] is None) else \
            [f"{r['id']}: a valuation needs both an amount and a currency"]
    known = [r[k] is not None for k in ("amount_m", "currency", "usd_m", "usd_basis")]
    if any(known) and not all(known):
        return [f"{r['id']}: amount, currency, US dollars and their basis must all be given or all be empty"]
    if (r["valuation_m"] is None) != (r["valuation_currency"] is None):
        return [f"{r['id']}: a valuation needs both an amount and a currency"]
    day_rate = r.get("usd_rate")
    out = []
    if (day_rate is None) != (r.get("usd_rate_from") is None):
        out.append(f"{r['id']}: a day's rate and the bank it came from must both be given")
    if day_rate and r["usd_basis"] != "converted":
        out.append(f"{r['id']}: has a usd_rate, but its US dollar value was not converted")
    return out + (_dollars(r, rates, day_rate) if all(known) else [])


def _dollars(r, rates, day_rate):
    if r["usd_basis"] == "stated":
        if r["currency"] == "USD" and r["usd_m"] != r["amount_m"]:
            return [f"{r['id']}: the US dollar value differs from the reported US dollar amount"]
        rate = rates.get(r["currency"], {}).get(r["date"][:4])
        if rate and abs(r["usd_m"] / (r["amount_m"] * rate["rate"]) - 1) > FURTHEST_FROM_RATE:
            return [f"{r['id']}: US${r['usd_m']}m is far from the yearly rate for that amount. Check for a slip"]
        return []
    rate = rates.get(r["currency"], {}).get(r["date"][:4])
    if rate is None:
        return [f"{r['id']}: no {r['currency']} rate for {r['date'][:4]}"]
    if bool(day_rate) != (r["date_precision"] == "day"):
        return [f"{r['id']}: " + ("uses a rate for one day, but its day isn't known" if day_rate else
                                  "its day is known, so it needs that day's rate")]
    if day_rate and abs(day_rate / rate["rate"] - 1) > FURTHEST_FROM_RATE:
        return [f"{r['id']}: the day's rate {day_rate} is far from the yearly rate. Check for a slip"]
    expected = round(r["amount_m"] * (day_rate or rate["rate"]), 2)
    if expected != r["usd_m"]:
        return [f"{r['id']}: converts to US${expected}m at the {'day' if day_rate else 'year'}'s rate, "
                f"but says US${r['usd_m']}m"]
    return []


def _order(name, kind, facts):
    known = [f["date"] for f in facts if f["date"] and dates.precision(f["date"])]
    days = [dates.as_day(x) for x in known]
    return [] if days == sorted(days) else [f"{name}: {kind} are out of date order"]


def _stopped(v):
    name, stop = v["id"], v["stopped_on"]
    if v["status"].startswith("Active") == (v["group"] == "stopped"):
        return [f"{name}: status '{v['status']}' does not fit its group"]
    if v["group"] != "stopped":
        return [f"{name}: has stopped_on but is not in the stopped group"] if stop else []
    if not stop:
        return [f"{name}: is stopped but has no stopped_on"]
    if not dates.precision(stop):
        return [f"{name}: stopped_on '{stop}' is badly formed"]
    if _later(v["rounds"][0]["date"], stop):
        return [f"{name}: stopped before its first round"]
    steps = [e for e in v["events"] if e["date"] and CLOSING_TYPES & set(e["types"])]
    if not any(e["date"] == stop and e["sources"] for e in steps):
        return [f"{name}: stopped_on '{stop}' matches no sourced closing event"]
    if steps[0]["date"] != stop:
        return [f"{name}: stopped_on '{stop}' is not the first step, which was {steps[0]['date']}"]
    return []


def everything(root=ROOT):
    """The facts, plus what a person has recorded about them."""
    from . import spot_check  # imported here because it needs CLOSING_TYPES from this file
    data = load(root)
    found = problems(data, root)
    if not found:
        found = spot_check.problems(data, spot_check.results(root), spot_check.picks(root))
        found += _corrections(data["corrections"])
    return data, found


def _corrections(corrections):
    address = corrections["address"]
    if address is None or re.match(r"(https://|mailto:)\S+$", address):
        return []
    return [f"corrections: '{address}' must be empty (null) or start with https:// or mailto:"]


def main(root=ROOT):
    try:
        data, found = everything(root)
    except BadFile as slip:
        print("PROBLEM", slip)
        return 1
    if found:
        print("\n".join("PROBLEM " + line for line in found))
        print(f"Data check: {len(found)} problem{'' if len(found) == 1 else 's'}.")
        return 1
    rounds = sum(len(v["rounds"]) for v in data["ventures"])
    events = sum(len(v["events"]) for v in data["ventures"])
    print(f"Data check: {len(data['ventures'])} ventures, {rounds} rounds, {events} events, "
          f"{len(data['sources'])} sources. No problems.")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
