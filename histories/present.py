"""Turns facts and calculated numbers into exactly what the site shows, wording included.

The site itself does no arithmetic on facts. It only places these values on the screen.
"""
import math
import re
from decimal import ROUND_HALF_UP, Decimal

from .calculate import STAGES, STEPS, facts_date, first_of_each_stage, match_month, work_out
from .check import CLOSING_TYPES
from .dates import as_day, in_words, precision
from .investors import clear_lead, investor_id, led, names_in, plain, split_names

SYMBOL = {"USD": "US$", "NZD": "NZ$", "AUD": "A$", "GBP": "£"}
NOT_STATED = "not stated"  # the report prints only $
NOT_DISCLOSED = "Not disclosed"
COUNTRY = {"NZ": "New Zealand", "AU": "Australia"}
TIMELINE_START = 2014
ACCESS = {
    "page read": ("read", "Page read"),
    "search result title only": ("headline", "Headline only"),
    "already in VEE's evidence": ("vee", "From earlier evidence"),
}
AI = "AI"  # an area of its own, on top of the area of the venture's industry
OVERSEAS = "overseas"
WHERE = {**COUNTRY, OVERSEAS: "Moved or based overseas"}
FURTHEST = ["Pre-seed", "Seed", "Series A", "Series B", "Series C or later"]
NO_STAGE = "No stage named"
GOING, ENDED = "Still going", "Closed, sold or in administration"
UNCONFIRMED_ACTIVE = "Active when last checked"
CLOSING_WORDS = {"closure": "closing", "receivership": "receivership", "administration": "administration",
                 "liquidation": "liquidation", "sale": "sale"}


# Numbers in words -----------------------------------------------------------------------------------

def _round(value, places):
    """Rounds halves up, as people expect, and drops trailing zeros."""
    text = str(Decimal(str(value)).quantize(Decimal(1).scaleb(-places), ROUND_HALF_UP))
    return text.rstrip("0").rstrip(".") if "." in text else text


def millions(n):
    if n >= 1000:
        return _round(n / 1000, 2) + "b"
    if n >= 100:
        return _round(n, 0) + "m"
    return _round(n, 2 if n < 10 else 1) + "m"


def money(amount, currency):
    if amount is None:
        return NOT_DISCLOSED
    if currency == NOT_STATED:
        return f"${millions(amount)}, currency not stated"
    return SYMBOL[currency] + millions(amount)


def three_figures(n):
    return float(f"{n:.3g}")


def as_reported(rounds):
    """The counted amounts in the currencies the reports gave, each currency added up on its own.

    None when that would only repeat the total, or when no amount is known.
    """
    sums = {}
    for r in rounds:
        if r["counts_in_total"] and r["amount_m"] is not None:
            sums[r["currency"]] = sums.get(r["currency"], 0) + r["amount_m"]
    if not sums.keys() - {"USD"}:
        return None
    return " + ".join(money(sums[c], c) for c in ("NZD", "AUD", "GBP", "USD", NOT_STATED) if c in sums)


def exchange(r, yearly):
    """How a round's US dollars were worked out, in one line."""
    if r["currency"] in (None, "USD", NOT_STATED):
        return None
    if r["usd_basis"] == "stated":
        return "US dollars given in a report"
    one = f"{SYMBOL[r['currency']]}1 = US$"
    if r.get("usd_rate"):
        return f"{one}{r['usd_rate']:.4f}, {r['usd_rate_from']}, latest rate by that day"
    year = r["date"][:4]
    return f"{one}{yearly[r['currency']][year]['rate']:.4f}, {yearly[r['currency']][year]['basis']} {year}"


def hedge(is_minimum, converted, may_count_twice=False):
    """The words before a sum: 'about' if any of it was converted, 'at least' if some is missing.

    A sum that may count the same money twice is no minimum, so it only ever says 'about'.
    """
    if may_count_twice:
        return "about"
    return " ".join(["at least"] * is_minimum + ["about"] * converted)


def _capital(text):
    return text[:1].upper() + text[1:]


def total(usd, words):
    """An unknown total is never shown as zero."""
    return _capital(f"{words} US${millions(three_figures(usd))}".strip()) if usd else "Not known"


def months_in_words(months):
    if months < 18:
        n = _round(months, 0)
        return f"{n} month" + ("" if n == "1" else "s")
    return _round(months / 12, 1) + " years"


def roughly(*date_texts):
    """A year alone counts as 1 July, so a length of time that uses one can be about six months out."""
    return "roughly " if any(precision(d) == "year" for d in date_texts) else ""


def furthest_stage(rounds):
    """The furthest stage any round was named after. A pre-Series A round is not a Series A."""
    reached = []
    for r in rounds:
        found = re.match(r"(Pre-seed|Seed|Series [A-Z])\b", r["label"])
        if found:
            reached.append(FURTHEST.index(found[1]) if found[1] in FURTHEST else len(FURTHEST) - 1)
    return FURTHEST[max(reached)] if reached else NO_STAGE


# Places on the timeline -----------------------------------------------------------------------------

def timeline_end(facts_as_of):
    """The timeline runs to the end of the year the facts were gathered in."""
    return int(facts_as_of[:4]) + 1


def shared_end(data):
    """One end for every startup's timeline: the year of the latest facts date, which may be a startup's own."""
    return timeline_end(max([data["facts_as_of"], *(facts_date(v, data) for v in data["ventures"])]))


def across(date_text, end):
    """Percent of the way along the timeline, which ends when the year `end` begins."""
    day = as_day(date_text)
    days_in_year = (day.replace(month=12, day=31) - day.replace(month=1, day=1)).days + 1
    year = day.year + (day.timetuple().tm_yday - 1) / days_in_year
    return round((year - TIMELINE_START) / (end - TIMELINE_START) * 100, 2)


def dot_size(usd):
    """Pixels across. Ten times the money adds about seven pixels, between 6 and 26."""
    return 8 if usd is None else round(max(6, min(26, 5 + 7 * math.log10(1 + usd))), 1)


# One venture ----------------------------------------------------------------------------------------

def place(v):
    if v.get("place"):
        return v["place"]
    country = COUNTRY[v["country"]]
    return v["city"] if country in v["city"] or "NZ" in v["city"] else f"{v['city']}, {country}"


def short_name(name):
    """For labels on charts, where space is tight."""
    return name if len(name) <= 14 else name.split(" ")[0]


def phone_name(name):
    return name if len(name) <= 9 else name.split(" ")[0]


def status_in_words(v, sources):
    if v["status"] != UNCONFIRMED_ACTIVE:
        return v["status"]
    used = {i for fact in v["rounds"] + v["events"] for i in fact["sources"]}
    newest = max((sources[i]["published"] for i in used if sources[i]["published"]), key=as_day, default=None)
    return f"Active. Last report found: {in_words(newest[:7])}" if newest else "Active"


def closing(v):
    """The event on the day a venture stopped. Its date is never joined to a later step, such as a liquidation."""
    if not v["stop"]:
        return None
    event = next(e for e in v["events"] if e["date"] == v["stop"] and CLOSING_TYPES & set(e["types"]))
    text = event["text"].split(". ")[0].rstrip(".")
    reported = "reported " if "reported" in text.lower() else ""  # the date is the report's, not the event's
    steps = " and ".join(CLOSING_WORDS[t] for t in event["types"] if t in CLOSING_WORDS)
    said = f"{text}, {in_words(v['stop'])}"
    return {"text": said, "tip": f"{said}.", "checked": event["human_checked"],
            "sold": not CLOSING_TYPES - {"sale"} & set(event["types"]),  # drawn as "sold", because × means it closed
            "figure": f"First known round to {reported}{steps}"}


def _converted(v, month=math.inf):
    """Whether any of the money counted by a given month was converted at an exchange rate."""
    return any(r["counts_in_total"] and r["usd_basis"] == "converted" and r["months"] <= month for r in v["rounds"])


def _sum_words(v, month=math.inf):
    """If money is known to be missing from the total, it may be missing from every step on the way there."""
    twice = any(r.get("may_be_in_a_later_round") for r in v["rounds"])
    return hedge(v["total_is_minimum"], _converted(v, month), twice)


def _leads(rounds):
    """Each lead investor once, even when it led one round alone and another with others."""
    names = [n for r in rounds if clear_lead(r) for n in names_in(clear_lead(r))]
    return ", ".join(dict.fromkeys(names)) or None


def _lead(r):
    return f"{r['lead']} ({r['lead_note']})" if r.get("lead_note") else r["lead"]


def _lead_parts(r, joined):
    """A clear lead in the words stored with the round, cut up so that each name can link to its investor's page."""
    parts = split_names(clear_lead(r)) if clear_lead(r) else []
    return [{"text": text, "investor": None if n % 2 else investor_id(joined.get(text, text))} for n, text in enumerate(parts)]


def _round_view(r, point, v, end, data):
    months, running = point
    words = _sum_words(v, r["months"])  # the last running total is the venture's total, so it says the same
    usd_text = None
    if r["currency"] not in (None, "USD", NOT_STATED):
        usd_text = ("" if r["usd_basis"] == "stated" else "about ") + "US$" + millions(r["usd_m"])
    value = None
    if r["valuation_m"] is not None:
        value = _value(r)
    return {
        "id": r["id"], "label": r["label"], "date": in_words(r["date"]),
        "amount": money(r["amount_m"], r["currency"]), "usd": usd_text, "rate": exchange(r, data["currency_rates"]),
        "lead": _lead(r), "lead_parts": _lead_parts(r, data["investor_names"]), "value": value, "note": r["note"], "sources": r["sources"],
        "disclosed": r["usd_m"] is not None, "counted": r["counts_in_total"], "checked": r["human_checked"],
        "months": months, "years": roughly(r["date"], v["rounds"][0]["date"]) + _round(months / 12, 1) if months else "0",
        "running_usd_m": running or None,  # nothing known yet is unknown, not zero
        "running": "Not known" if not running else f"{words} US${millions(running)}".strip(),
        "x": across(r["date"], end), "dot": dot_size(r["usd_m"]),
    }


def _value(r):
    assumed = ", currency assumed" if r.get("valuation_currency_assumed") else ""
    return ("Above " if r["valuation_is_minimum"] else "") + money(r["valuation_m"], r["valuation_currency"]) + assumed


def _outcome(v):
    """What is known about a look-alike since, in a few words."""
    if v["stop"]:
        return closing(v)["text"]
    last = v["rounds"][-1]
    return f"Latest known round: {last['label']}, {last['date'][:4]}"


def _look_alikes(v, by_id):
    if not v["similar"]:
        return None
    months = match_month(v)
    basis = "the size of the first known round" if v["similar_months"] < 2 else \
        f"known money raised in the {months_in_words(months)} after the first known round"

    def raised(one, usd):
        return f"{hedge(one['total_is_minimum'], _converted(one, months))} US${millions(usd)}".strip()

    return {
        "basis": f"Matched on {basis} ({v['name']}: {raised(v, v['similar_own'])}). Size only, not industry.",
        "caution": "This says nothing about how any of them will do.",
        "ventures": [{"id": s["id"], "name": by_id[s["id"]]["name"], "industry": s["industry"],
                      "raised": f"{raised(by_id[s['id']], s['usd'])} at that point",
                      "stopped": bool(by_id[s["id"]]["stop"]), "outcome": _outcome(by_id[s["id"]])}
                     for s in v["similar"]],
    }


def _gaps(v):
    """Every step, with the months it took, or which round was not found."""
    first, out = first_of_each_stage(v["rounds"]), {}
    for step, a, b in zip(STEPS, STAGES, STAGES[1:]):
        if step in v["gaps"]:
            months = v["gaps"][step]
            out[step] = {"months": months, "text": f"{roughly(first[a], first[b])}{_round(months, 0)} mo"}
        else:
            out[step] = {"months": None, "text": f"No {b if b not in first else a} found"}
    return out


def _no_line(v):
    """Why there is nothing to draw, for a venture with no amount known in US dollars."""
    if v["total_usd_m"]:
        return None
    if any(r["currency"] == NOT_STATED for r in v["rounds"]):
        return f"{v['name']} has no line, because its reports print only $ and don’t say which dollars."
    return f"{v['name']} has no line, because the amounts of its rounds were not disclosed."


def _total_view(v, facts):
    twice = [r for r in v["rounds"] if r.get("may_be_in_a_later_round")]
    words = _sum_words(v)
    note = facts.get("total_note")
    if twice:
        r = twice[0]
        note = f"May count {money(r['amount_m'], r['currency'])} twice. See the {in_words(r['date'][:7], long=True)} round."
    elif not note and any(r["currency"] == NOT_STATED and r["counts_in_total"] for r in v["rounds"]):
        note = "Leaves out money reported only as $, because it doesn’t say which dollars."
    known = bool(v["total_usd_m"])
    return {"total": total(v["total_usd_m"], words), "total_words": _capital(words) if known and words else None,
            "total_amount": total(v["total_usd_m"], ""), "total_note": note,
            "total_reported": as_reported(v["rounds"])}


def _filters(facts, areas):
    """What the list can be filtered by. A venture can be in two areas, and in both its own country and overseas."""
    area = next(a["name"] for a in areas if facts["industry"] in a["industries"])
    return {
        "areas": [area] + [AI] * ("ai_source" in facts),
        "where": [facts["country"]] + [OVERSEAS] * ("overseas" in facts),
        "stage": furthest_stage(facts["rounds"]),
        "state": ENDED if facts["stopped_on"] else GOING,
    }


def _venture_view(v, by_id, facts, group_names, data):
    facts_as_of = facts_date(facts, data)
    end = shared_end(data)
    rounds = [_round_view(r, p, v, end, data) for r, p in zip(v["rounds"], v["curve"])]
    first, last, stopped = rounds[0], rounds[-1], bool(v["stop"])
    value, status = v["value"], status_in_words(v, data["sources"])
    leads = list(dict.fromkeys(r["lead"] for r in v["rounds"] if r["lead"]))
    valued = next((r for r in reversed(v["rounds"]) if r["valuation_m"] is not None), None)
    return {
        "id": v["id"], "name": v["name"], "short_name": short_name(v["name"]),
        "phone_name": phone_name(v["name"]), "what": v["what"],
        **_filters(facts, data["areas"]),
        "ai_source": facts.get("ai_source"), "overseas": facts.get("overseas"),
        "place": place(facts), "industry": v["industry"], "group": v["group"], "group_name": group_names[v["group"]],
        "status": status, "stopped": stopped, "closing": closing(v),
        "founded": v["founded"], "founded_sources": facts["founded_sources"],
        **_total_view(v, facts),
        "total_usd_m": v["total_usd_m"] or None,
        "latest": status if stopped else f"{last['label']}, {last['date']}",
        "value": None if value is None else {
            "text": _value(valued), "date": in_words(value["date"])},
        "months": v["end"],
        "followed": _capital(roughly(v["rounds"][0]["date"], v["stop"] or facts_as_of) + months_in_words(v["end"])),
        "early_rounds_missing": v["partial"], "leads": _leads(v["rounds"]),
        "first_round": first, "latest_round": last, "rounds": rounds,
        "events": [{"id": e["id"], "date": in_words(e["date"]) or "Date not found", "text": e["text"],
                    "types": e["types"], "sources": e["sources"], "checked": e["human_checked"]} for e in v["events"]],
        "conflicts": v["conflicts"], "unknown": v["unknown"],
        "gaps": _gaps(v),
        "look_alikes": _look_alikes(v, by_id),
        "line": {"from": first["x"], "to": across(v["stop"] or facts_as_of, end)},
        "facts_as_of": in_words(facts_as_of, long=True), "no_line": _no_line(v),
        "search": plain(" ".join([v["name"], v["what"], v["city"], v["industry"], *leads, facts.get("overseas", {}).get("text", "")])),
    }


# Investors ------------------------------------------------------------------------------------------

def _count(n, thing):
    return f"{n} {thing}" + ("" if n == 1 else "s")


def _investor_view(one, by_id):
    """An investor and the rounds it led. An amount is only ever the whole round's, never the investor's."""
    rounds = []
    for r in one["rounds"]:
        v = by_id[r["venture"]]
        shown = next(x for x in v["rounds"] if x["id"] == r["round"])
        amount = NOT_DISCLOSED.lower() if shown["amount"] == NOT_DISCLOSED else ", ".join(filter(None, [shown["amount"], shown["usd"]]))
        rounds.append({**r, "also": [{"id": investor_id(n), "name": n} for n in r["also"]],
                       "tip": f"{v['name']}: {shown['label']}, {shown['date']}. Whole round: {amount}."})
    return {
        "id": one["id"], "name": one["name"], "ventures": one["ventures"],
        "ventures_text": _count(one["ventures"], "venture"), "rounds_text": _count(len(rounds), "round"),
        "rounds": rounds,
        "search": plain(" ".join(dict.fromkeys([one["name"], *one["spellings"], *(by_id[r["venture"]]["name"] for r in rounds)]))),
    }


def _who_led(data):
    """How many rounds have a reported lead, and why the others are left out."""
    rounds = [r for v in data["ventures"] for r in v["rounds"]]
    known = sum(bool(clear_lead(r)) for r in rounds)
    doubtful = sum(bool(r.get("lead_note")) for r in rounds)
    missing = len(rounds) - known - doubtful
    without = [f"no lead was found for {missing}"] * bool(missing) + [f"the lead is in doubt for {doubtful}"] * bool(doubtful)
    text = f"Reports say who led {known} of the {len(rounds)} rounds here."
    return f"{text} {_capital(', and '.join(without))}." if without else text


# The whole site -------------------------------------------------------------------------------------

def _orders(ventures):
    """The three sort orders, as lists of ids."""
    raised = sorted(ventures, key=lambda v: -(v["total_usd_m"] or 0))
    recent = sorted(ventures, key=lambda v: as_day(v["rounds"][-1]["date"]), reverse=True)
    return {"group": [v["id"] for v in ventures], "raised": [v["id"] for v in raised],
            "recent": [v["id"] for v in recent]}


def _sources(data):
    used = {}
    for v in data["ventures"]:
        ids = [*v["founded_sources"], *filter(None, [v.get("ai_source"), v.get("overseas", {}).get("source")])]
        for fact in v["rounds"] + v["events"]:
            ids += fact["sources"]
        for i in ids:
            used.setdefault(i, {})[v["id"]] = v["name"]
    names = {v["name"]: v["id"] for v in data["ventures"]}
    out = {}
    for key, s in data["sources"].items():
        # A source behind a disagreement backs no single fact, so fall back on its own note of what it supports.
        ventures = used.get(key) or {names[n]: n for n in (x.split(":")[0] for x in s["supports"]) if n in names}
        code, text = ACCESS[s["access"]]
        out[key] = {"url": s["url"], "publisher": s["publisher"], "title": s["title"],
                    "published": in_words(s["published"]), "retrieved": in_words(s["retrieved"]),
                    "access": code, "access_text": text,
                    "ventures": [{"id": i, "name": n} for i, n in ventures.items()]}
    return out


def _introduction(data):
    """Says how the list was chosen, because the groups invite a comparison it can't support."""
    ventures = data["ventures"]
    au = [v for v in ventures if v["country"] == "AU"]
    closed = [v for v in ventures if v["group"] == "stopped"]
    text = f"{len(ventures)} real New Zealand and Australian ventures, picked by hand."
    late = sum(v["group"] == "series-c-plus" for v in au)
    from_nz = sum(v["country"] == "NZ" for v in closed)
    if not (late and from_nz):
        return text, "So this can’t show success rates."
    return text, (f"{_capital(_share(late, len(au)))} Australian ones reached Series C, and {_share(from_nz, len(closed))} that "
                  "closed, were sold or went into administration are from New Zealand. So this can’t show success rates or "
                  "compare the two countries.")


def _share(some, everyone):
    return f"all {everyone}" if some == everyone else f"{some} of the {everyone}"


def _dates(data):
    """Which facts have which date. Ventures added later were looked at later than the rest."""
    text = f"Facts as of {in_words(data['facts_as_of'], long=True)}"
    later = {}
    for v in data["ventures"]:
        if facts_date(v, data) != data["facts_as_of"]:
            later.setdefault(v["facts_as_of"], []).append(v["name"])
    if len(later) > 1:
        count = sum(len(names) for names in later.values())
        first, last = in_words(min(later), long=True), in_words(max(later), long=True)
        return f"{text}, or {first} to {last} for the {count} ventures added later."
    for day, names in sorted(later.items()):
        who = f"the {len(names)} ventures added later" if len(names) > 1 else f"{names[0]}, added later"
        text += f", or {in_words(day, long=True)} for {who}"
    return text + "."


def _sourced(data):
    facts = [f for v in data["ventures"] for f in v["rounds"] + v["events"]]
    return f"All {len(facts)} rounds and events link to the public reports behind them."


def _choices(names, ventures, field):
    """Each choice in a filter with how many ventures it leaves, without the empty ones."""
    counts = [(id, name, sum(id in v[field] if isinstance(v[field], list) else id == v[field] for v in ventures))
              for id, name in names]
    return [{"id": id, "name": name, "count": n} for id, name, n in counts if n]


def site(data):
    """The one file the site reads."""
    worked = work_out(data)
    by_id = {v["id"]: v for v in worked["ventures"]}
    raw = {v["id"]: v for v in data["ventures"]}
    groups = data["collection"]["groups"]
    group_names = {g["id"]: g["name"] for g in groups}
    ventures = [_venture_view(v, by_id, raw[v["id"]], group_names, data) for v in worked["ventures"]]
    shown = {v["id"]: v for v in ventures}
    same = lambda names: [(n, n) for n in names]  # noqa: E731
    sources = _sources(data)
    end = shared_end(data)
    introduction, selection = _introduction(data)
    count = lambda code: sum(s["access"] == code for s in sources.values())  # noqa: E731
    return {
        "facts_as_of": in_words(data["facts_as_of"], long=True),
        "facts_dates": _dates(data),
        "gathered_on": in_words(data["collection"]["gathered_on"], long=True),
        "introduction": introduction, "selection": selection,
        "sourced": _sourced(data),
        "corrections": data["corrections"]["address"],
        "caveats": data["collection"]["caveats"],
        "timeline": [{"year": y, "x": across(f"{y}-01-01", end)} for y in range(TIMELINE_START, end, 2)],
        "groups": groups,
        "filters": {
            "where": _choices(WHERE.items(), ventures, "where"),
            "area": _choices(same([AI, *(a["name"] for a in data["areas"])]), ventures, "areas"),
            "stage": _choices(same([*FURTHEST, NO_STAGE]), ventures, "stage"),
            "state": _choices(same([GOING, ENDED]), ventures, "state"),
        },
        "orders": _orders(worked["ventures"]),
        "steps": [{"name": s, "middle_months": worked["medians"][s]["median"],
                   "ventures": worked["medians"][s]["n"]} for s in STEPS],
        "ventures": ventures,
        "investors": [_investor_view(i, shown) for i in led(data["ventures"], data["investor_names"])],
        "who_led": _who_led(data),
        "who_led_caution": "The list was picked by hand, so this can’t show who invests well.",
        "sources": sources,
        "source_counts": {"all": len(sources), **{c: count(c) for c in ("read", "headline", "vee")}},
        "venture_firms": data["venture_firms"],
    }
