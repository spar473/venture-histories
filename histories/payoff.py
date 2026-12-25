"""The sums on the Payoff page, and a table of worked cases to hold the browser to them.

The page runs on what a visitor types, so it has to do its sums in the browser (site/src/payoff.ts). That is the one
exception to "Python works out every number". Everything there is written here too, and the site's tests compare the
two on every case below. If you change one, change the other.
"""
from decimal import ROUND_HALF_UP, Decimal

MOST_ROUNDS = 20
MOST_MILLIONS = 10_000_000  # US$10 trillion. A bigger answer means a slip in the numbers typed
MOST_MONTHS = 1200


def deal(cheque, valuation, rounds, given_up, wanted):
    """What a sale must reach. Money in millions, given_up in percent, wanted as times the cheque. None is an empty box."""
    for name, value in (("cheque", cheque), ("valuation", valuation)):
        if value is None:
            return {"problem": f"no_{name}"}
        if value <= 0:
            return {"problem": f"{name}_zero"}
    if cheque > valuation:
        return {"problem": "cheque_over_valuation"}
    if rounds is None:
        return {"problem": "no_rounds"}
    if rounds < 0 or rounds != int(rounds):
        return {"problem": "rounds_not_whole"}
    if rounds > MOST_ROUNDS:
        return {"problem": "too_many_rounds"}
    if given_up is None:
        return {"problem": "no_given_up"}
    if given_up < 0 or given_up > 100:
        return {"problem": "given_up_not_a_share"}
    if given_up == 100 and rounds > 0:
        return {"problem": "all_given_up"}
    if wanted is None:
        return {"problem": "no_wanted"}
    if wanted <= 0:
        return {"problem": "wanted_zero"}
    kept = (1 - given_up / 100) ** rounds
    start = cheque / valuation
    sale, money_back = wanted * valuation / kept, valuation / kept
    if max(sale, money_back) > MOST_MILLIONS:
        return {"problem": "too_big"}
    return {"start": start, "end": start * kept, "sale": sale, "money_back": money_back}


def runway(raised, spending):
    """Months the money lasts. Raised in millions, spending in thousands a month."""
    if raised is None:
        return {"problem": "no_raised"}
    if raised <= 0:
        return {"problem": "raised_zero"}
    if spending is None:
        return {"problem": "no_spending"}
    if spending <= 0:
        return {"problem": "spending_zero"}
    months = raised * 1000 / spending
    return {"problem": "lasts_too_long"} if months > MOST_MONTHS else {"months": months}


def _fixed(n, places):
    """Halves round up, as they do in the browser."""
    text = str(Decimal(n).quantize(Decimal(1).scaleb(-places), ROUND_HALF_UP))
    return text.rstrip("0").rstrip(".") if "." in text else text


def in_millions(n):
    if n < 0.05:
        return "under US$0.1m"
    for size, letter in ((1_000_000, "t"), (1000, "b")):
        if n >= size * 0.99995:
            return f"US${_fixed(n / size, 1)}{letter}"
    return f"US${_fixed(n, 1)}m"


def in_percent(share):
    return "under 0.01%" if share < 0.0001 else f"{_fixed(share * 100, 2)}%"


def in_months(months):
    if months < 0.95:
        return "under 1 month"
    text = _fixed(months, 1 if months < 10 else 0)
    return f"{text} month" + ("" if text == "1" else "s")


# Cases ----------------------------------------------------------------------------------------------

EXAMPLE = dict(cheque=0.25, valuation=10, rounds=3, given_up=20, wanted=10)
DEALS = [
    {}, dict(rounds=0), dict(rounds=1), dict(rounds=MOST_ROUNDS), dict(rounds=21), dict(rounds=2.5), dict(rounds=-1), dict(rounds=None),
    dict(given_up=0), dict(given_up=12.5), dict(given_up=99), dict(given_up=99.9, rounds=4), dict(given_up=100), dict(given_up=100, rounds=0),
    dict(given_up=101), dict(given_up=-5), dict(given_up=None),
    dict(cheque=10), dict(cheque=10.01), dict(cheque=0.0001), dict(cheque=0), dict(cheque=-1), dict(cheque=None),
    dict(valuation=0.25), dict(valuation=0.2), dict(valuation=0), dict(valuation=-10), dict(valuation=None), dict(valuation=1234.5),
    dict(wanted=1), dict(wanted=0.5), dict(wanted=0.001, valuation=0.25), dict(wanted=0), dict(wanted=-3), dict(wanted=None),
    dict(wanted=100, valuation=99, rounds=0), dict(wanted=99.996, rounds=0), dict(wanted=1000, valuation=1000, rounds=0), dict(wanted=1000, valuation=900, rounds=10),
    dict(cheque=None, valuation=None, rounds=None, given_up=None, wanted=None),
]
RUNWAYS = [(2, 80), (2, 0), (2, -5), (2, None), (0, 80), (-1, 80), (None, 80), (None, None), (0.05, 100), (0.095, 100), (0.0949, 100),
           (0.1, 100), (0.995, 100), (0.25, 100), (1, 100), (1.05, 100), (120, 100), (120.1, 100), (3.5, 250), (0.1234, 12.34)]


def cases():
    """Every case with its answer and the words shown for it."""
    deals, runways = [], []
    for change in DEALS:
        typed = {**EXAMPLE, **change}
        answer = deal(**typed)
        words = None if "problem" in answer else {
            "start": in_percent(answer["start"]), "end": in_percent(answer["end"]),
            "sale": in_millions(answer["sale"]), "money_back": in_millions(answer["money_back"])}
        deals.append({"typed": typed, "answer": answer, "words": words})
    for raised, spending in RUNWAYS:
        answer = runway(raised, spending)
        runways.append({"typed": {"raised": raised, "spending": spending}, "answer": answer,
                        "words": None if "problem" in answer else in_months(answer["months"])})
    return {"deals": deals, "runways": runways}
