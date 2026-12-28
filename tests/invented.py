"""Small invented ventures for the tests. None of these companies exist."""


def round_(id, date, label, amount=None, currency="USD", usd=None, basis=None, **more):
    precision = {4: "year", 7: "month", 10: "day"}[len(date)]
    known = amount is not None
    return {
        "id": id, "date": date, "date_precision": precision, "label": label,
        "amount_m": amount, "currency": currency if known else None,
        "usd_m": (amount if usd is None else usd) if known else None,
        "usd_basis": (basis or "stated") if known else None,
        "lead": None, "valuation_m": None, "valuation_currency": None, "valuation_is_minimum": False,
        "counts_in_total": True, "note": None, "sources": ["s1"], "human_checked": False, **more,
    }


def event(id, date, types, text="Something happened.", **more):
    precision = {0: "unknown", 4: "year", 7: "month", 10: "day"}[len(date or "")]
    return {"id": id, "date": date, "date_precision": precision, "types": types, "text": text,
            "sources": ["s1"], "human_checked": False, **more}


def venture(id, rounds, events=(), group="active", stopped_on=None, **more):
    missing = any(r["amount_m"] is None for r in rounds)
    return {
        "id": id, "name": id.title(), "country": "NZ", "city": "Testville", "founded": None,
        "founded_sources": [], "group": group, "what": "An invented venture.", "industry": "Toys",
        "status": "Liquidated" if group == "stopped" else "Active", "rounds": rounds, "events": list(events),
        "conflicts": [], "unknown": [], "total_is_minimum": missing, "early_rounds_missing": False,
        "stopped_on": stopped_on, **more,
    }


def dataset(*ventures, as_of="2024-01-01"):
    return {
        "facts_as_of": as_of,
        "collection": {
            "format": "test", "gathered_on": as_of, "gathered_by": "nobody", "revised_on": as_of, "caveats": [],
            "groups": [{"id": "active", "name": "Going"}, {"id": "stopped", "name": "Stopped"}],
            "venture_order": [v["id"] for v in ventures],
        },
        "ventures": list(ventures), "file_names": [v["id"] for v in ventures],
        "sources": {"s1": {"id": "s1", "url": "https://example.com/1", "publisher": "Example News",
                           "title": "An invented story", "published": "2020-02", "retrieved": as_of,
                           "access": "page read", "supports": [f"{v['name']}: everything" for v in ventures]}},
        "currency_rates": {"NZD": {"2020": {"rate": 0.65, "basis": "average of the year"}}},
        "industries": ["Toys", "Hats"], "areas": [{"name": "Things", "industries": ["Toys", "Hats"]}], "venture_firms": [],
        "investor_names": {}, "corrections": {"address": None},
    }
