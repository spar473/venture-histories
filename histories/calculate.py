"""Every calculation behind the site: running totals, time between rounds, middle values, look-alikes.

Nothing here reads today's date. Lines run to `facts_as_of`, or to the day a venture stopped.
"""
import math
import re
from statistics import median

from .dates import as_day, months_between

STAGES = ["Seed", "Series A", "Series B", "Series C"]
STEPS = ["Seed to A", "Series A to B", "Series B to C"]
MATCH_MONTHS = 24      # look-alikes are matched on money raised by this month, or by current age if younger
FOLLOWED_MONTHS = 12   # a look-alike must be followed this much longer, or have stopped
LOOK_ALIKES = 3


def running_total(rounds):
    """[months since the first round, US$m raised so far] for each round.

    An undisclosed amount adds nothing, so the line is flat there. Nor does one whose currency the report didn't
    state, or a round that `counts_in_total: false` marks as part of another round.
    """
    first = as_day(rounds[0]["date"])
    so_far, points = 0, []
    for r in rounds:
        if r["counts_in_total"] and r["usd_m"] is not None:
            so_far += r["usd_m"]
        points.append([months_between(first, as_day(r["date"])), round(so_far, 2)])
    return points


def facts_date(v, data):
    """Ventures added later were looked at on a later day than the rest."""
    return v.get("facts_as_of") or data["facts_as_of"]


def followed_for(v, facts_as_of):
    """Months from the first known round to the day it stopped, or to the facts date."""
    end = v["stopped_on"] or facts_as_of
    return months_between(as_day(v["rounds"][0]["date"]), as_day(end))


def stage(label):
    """'Series B extension' and 'Series B first money' are both part of Series B."""
    return re.split(r" (?:top|ext|first|final)", label)[0]


def first_of_each_stage(rounds):
    first = {}
    for r in rounds:
        first.setdefault(stage(r["label"]), r["date"])
    return first


def time_between_rounds(rounds):
    """Months between the first round with each label, for labels that follow each other."""
    first = {label: as_day(date) for label, date in first_of_each_stage(rounds).items()}
    return {step: months_between(first[a], first[b])
            for step, a, b in zip(STEPS, STAGES, STAGES[1:]) if a in first and b in first}


def middle_values(all_gaps):
    out = {}
    for step in STEPS:
        known = [gaps[step] for gaps in all_gaps if step in gaps]
        out[step] = {"median": round(median(known)) if known else None, "n": len(known)}
    return out


def raised_by(points, month):
    """US$m raised by a given month. Zero means nothing known yet, never 'raised nothing'."""
    return max((usd for at, usd in points if at <= month), default=0)


def match_month(v):
    return min(MATCH_MONTHS, max(v["end"], 0))


def look_alikes(v, ventures):
    """The three ventures whose money raised by the same month is closest, as a ratio.

    Closeness is |ln(theirs / ours)|, so half as much and twice as much are equally far away.
    """
    month = match_month(v)
    out = {"similar": [], "similar_months": round(month)}
    ours = raised_by(v["curve"], month)
    if v["partial"] or ours <= 0:
        return out
    found = []
    for other in ventures:
        theirs = raised_by(other["curve"], month)
        if other["id"] == v["id"] or other["partial"] or theirs <= 0:
            continue
        if other["group"] != "stopped" and other["end"] < month + FOLLOWED_MONTHS:
            continue
        found.append((abs(math.log(theirs / ours)), other["id"], round(theirs, 1), other["industry"]))
    found.sort()
    out["similar"] = [{"id": i, "usd": usd, "industry": industry} for _, i, usd, industry in found[:LOOK_ALIKES]]
    out["similar_own"] = round(ours, 1)
    return out


def latest_value(rounds):
    for r in reversed(rounds):
        if r["valuation_m"] is not None:
            return {"m": r["valuation_m"], "c": r["valuation_currency"],
                    "min": r["valuation_is_minimum"], "date": r["date"]}
    return None


def work_out(data):
    """Everything calculated, in the same shape as tests/reference/page-data.json."""
    ventures = []
    for v in data["ventures"]:
        points = running_total(v["rounds"])
        ventures.append({
            **{k: v[k] for k in ("id", "name", "country", "city", "founded", "group", "industry", "what",
                                 "status", "events", "conflicts", "unknown", "total_is_minimum")},
            "rounds": [{**r, "months": at} for r, (at, _) in zip(v["rounds"], points)],
            "curve": points,
            "total_usd_m": points[-1][1],
            "stop": v["stopped_on"],
            "end": followed_for(v, facts_date(v, data)),
            "gaps": time_between_rounds(v["rounds"]),
            "partial": v["early_rounds_missing"],
            "value": latest_value(v["rounds"]),
        })
    for v in ventures:
        v.update(look_alikes(v, ventures))
    return {
        "facts_as_of": data["facts_as_of"],
        "medians": middle_values([v["gaps"] for v in ventures]),
        "groups": data["collection"]["groups"],
        "pages": data["venture_firms"],
        "ventures": ventures,
        "sources": {k: {"u": s["url"], "p": s["publisher"], "t": s["title"], "d": s["published"],
                        "r": s["retrieved"], "a": s["access"]} for k, s in data["sources"].items()},
    }
