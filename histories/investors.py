"""Which investors were reported to have led which rounds.

A round counts only when its lead is clear. A lead_note says the lead is doubtful, so that round is left out.
"""
import re
import unicodedata

from .dates import as_day

BETWEEN_NAMES = re.compile(r"(, and |, | and )")


def plain(text):
    """For searching: lower case, without accents, so 'matu' finds Matū."""
    split = unicodedata.normalize("NFKD", text)
    return "".join(c for c in split if not unicodedata.combining(c)).lower()


def split_names(lead):
    """'Tencent and Sequoia China' becomes ['Tencent', ' and ', 'Sequoia China']. Every second part is a name."""
    return BETWEEN_NAMES.split(lead)


def names_in(lead):
    return split_names(lead)[::2]


def clear_lead(r):
    """The lead as it is stored, or None when nobody was found or the lead is doubtful."""
    return None if r.get("lead_note") else r["lead"] or None


def investor_id(name):
    """The part of the link that names an investor: 'Matū Karihi' becomes 'matu-karihi'."""
    return re.sub(r"[^a-z0-9]+", "-", plain(name)).strip("-")


def led(ventures, joined):
    """Every investor with a clear lead, with its rounds in date order.

    `joined` turns another spelling into the name to show. Most ventures first, then most rounds, then by name.
    """
    found = {}
    rounds = [(v, r) for v in ventures for r in v["rounds"] if clear_lead(r)]
    for v, r in sorted(rounds, key=lambda pair: as_day(pair[1]["date"])):
        together = {}  # name to show: the spellings stored with this round
        for stored in names_in(clear_lead(r)):
            together.setdefault(joined.get(stored, stored), []).append(stored)
        for name, stored in together.items():
            one = found.setdefault(name, {"id": investor_id(name), "name": name, "spellings": [], "rounds": []})
            one["spellings"] += [s for s in stored if s not in one["spellings"]]
            one["rounds"].append({"venture": v["id"], "round": r["id"], "also": [n for n in together if n != name]})
    for one in found.values():
        one["ventures"] = len({r["venture"] for r in one["rounds"]})
    return sorted(found.values(), key=lambda i: (-i["ventures"], -len(i["rounds"]), plain(i["name"]), i["name"]))
