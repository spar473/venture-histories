"""Our numbers against reference/page-data.json, which came with the approved prototype.

The facts will be corrected and added to, and the reference won't. So the test first undoes every change listed
below, on a copy, and then works everything out and compares. The calculations stay fully compared, and one
corrected amount is one line here, however many totals and matches it moves.

The old wording in this file and in the reference is kept only for this comparison. Some of it was withdrawn
because the sources didn't support it. Don't quote it.
"""
import copy
from datetime import date

import pytest

from histories.calculate import work_out
from histories.dates import as_day
from histories.files import ROOT, load, read_json
from histories.tables import SOMETIMES

REFERENCE = ROOT / "tests/reference/page-data.json"
CHANGES = read_json(ROOT / "tests/reference/changes.json")

# Facts corrected since the reference was made. "id" is a round, event, venture or source, a yearly rate such as
# "NZD-2020", "collection" or "facts_as_of".
#   {"id": "halter-r2", "field": "amount_m", "was": 8, "now": 8.5, "why": "The release says NZ$8.5m"},
# An amount in another currency needs a second line for its usd_m.
CORRECTED = CHANGES["corrected"]
# Ids of rounds, events, ventures and sources added since. A round that uses a new source also needs a line in
# "corrected" for its "sources".
ADDED_SINCE = CHANGES["added"]
# Taken out since: from what, its old place there, the whole old entry, and why.
#   ("halter rounds", 2, {...}, "The same round was listed twice"),
#   ("ventures", 14, {...}, "The company asked, and the owner agreed"),
#   ("sources", "halt-x", {...}, "The page was about another company"),
TAKEN_OUT = []

# Wording changed on purpose, with the reason for each: the path the failing test prints, the old text and the new.
EXPECTED = {
    # An event with no date was an empty text. Unknown is now null.
    "ventures.advanced-navigation.events.0.date": ("", None),
    # The reader sees a site, not a file.
    "ventures.halter.conflicts.0": (
        "Whether the NZ$8m reported in July 2018 is the Series A itself or money after it. "
        "NZ Herald treats it as the Series A, and this file follows that.",
        "Whether the NZ$8m reported in July 2018 is the Series A itself or money after it. "
        "NZ Herald treats it as the Series A, and this site follows that."),
    # Reworded on the owner's request. The lead itself did not change.
    "ventures.exaba.rounds.0.note": (
        "Reported as nearly $12 million. The lead comes from Cap Table NZ.",
        "Reported as nearly $12 million. The lead investor rests on Cap Table NZ alone."),
    # Said "below", which was only true in a list that ran oldest first.
    "ventures.ubco.rounds.4.note": (
        "Announced as the anchor of the coming Series B, so it is very likely part of the NZ$35m below. "
        "Not added to the total, to avoid counting it twice. Not confirmed.",
        "Announced as the anchor of the coming Series B, so it is very likely part of the NZ$35m round of "
        "January 2023. Not added to the total, to avoid counting it twice. Not confirmed."),

    # Wording changed after the reviews. No amount, date, lead or source changed. See docs/REVIEW.md.
    # The record does not show that all ten were "sold off".
    "groups.3.name": ("Closed, sold off or in administration", "Closed, sold or in administration"),
    # Says which currency was assumed, as the other notes do.
    "ventures.crimson.rounds.0.note": (
        "Currency printed only as $.", "Currency printed only as $, so US dollars are assumed."),
    "ventures.dawn-aerospace.rounds.0.note": (
        "Currency printed only as $.", "Currency printed only as $, so NZ dollars are assumed."),
    # Three notes name a source that has no link in the package.
    "ventures.advanced-navigation.rounds.2.note": (
        "US$103m comes from a Dealroom headline.",
        "US$103m comes from a Dealroom headline. No link to it was kept."),
    "ventures.heidi.conflicts.0": (
        "Founded 2021 (Startup Daily) or 2019 (Wikipedia).",
        "Founded 2021 (Startup Daily) or 2019 (Wikipedia). No link to the Wikipedia page was kept."),
    "ventures.neara.conflicts.0": (
        "Seedtable lists the Series C as US$45m and the valuation as 11.0B. Both look like errors, and the "
        "company’s own figures are used.",
        "Seedtable lists the Series C as US$45m and the valuation as 11.0B. Those differ from the company’s own "
        "figures, which are used here. No link to the Seedtable page was kept."),
    # Adds the sum that explains the difference.
    "ventures.partly.conflicts.1": (
        "Newswire’s total of US$92.4m is higher than these rounds add up to.",
        "Newswire’s total of US$92.4m is higher than these rounds add up to. It equals the four amounts added as "
        "printed, without converting the NZ dollars."),
    # Names who reported it, and no longer follows the publisher's headline.
    "ventures.heidi.events.0.text": (
        "Cut headcount by 18% and two cofounders left, weeks after the Series C.",
        "Startup Daily reported that headcount was cut by 18% and that two cofounders had left."),
    # Read as if the liquidators owed the money, and did not say who reported it.
    "ventures.winely.events.0.text": (
        "Liquidators appointed by special shareholder resolution, owing more than NZ$2.2m.",
        "Shareholders appointed liquidators by special resolution. The Otago Daily Times reported liabilities of "
        "more than NZ$2.2m."),
    # The date is the report's.
    "ventures.nyriad.events.0.text": (
        "Winding down after selling most of its assets.",
        "Winding down reported. It had sold most of its assets."),
    # Nothing here shows that any tokens were sold.
    "ventures.futureverse.conflicts.0": (
        "BusinessDesk dates the company to 2023, which is not used here. OpenCorporates shows the legal company, "
        "Futureverse Corporation Limited, was formerly named Centrality Limited, which points to an earlier "
        "registration. The incorporation date still needs a Companies Office check.",
        "BusinessDesk dates the company to 2023, which is not used here. OpenCorporates shows the legal company, "
        "Futureverse Corporation Limited, was formerly named Centrality Limited, which points to an earlier "
        "registration. The link is on the Sources page. The incorporation date still needs a Companies Office check."),
    "ventures.futureverse.unknown.0": (
        "Money from token sales", "Whether it raised any money outside the 2023 Series A"),
    # Judgements about named firms, and dates written like the rest of the site.
    "pages.4.note": ("About 67 names. Status text on the page is unreliable.", "About 67 names."),
    "pages.17.note": (
        "Eight names: Crimson Education, Starboard Maritime, Oritain, Macroactive and Emerge Bank (venture fund), "
        "Abe’s Bagels (acquired) and Echo Tech (private equity), Starling Bank (international). Many logos have no "
        "name. Contented, whose seed Altered led, is not named.",
        "Eight names: Crimson Education, Starboard Maritime, Oritain, Macroactive and Emerge Bank (venture fund), "
        "Abe’s Bagels (acquired) and Echo Tech (private equity), Starling Bank (international). Many logos have no "
        "name."),
    "pages.23.note": ("Checked again 2026-12-23. The page still shows no companies.",
                      "Checked again on 23 Dec 2026. The page listed no companies."),
    "pages.24.note": (
        "Checked again 2026-12-23. The site returned an error, and a third-party list showed no companies.",
        "Checked again on 23 Dec 2026. The site returned an error, and a third-party list showed no companies."),
    "pages.25.note": ("No site or portfolio page found on 2026-12-23. Only paid database profiles.",
                      "No site or portfolio page found on 23 Dec 2026. Only paid database profiles."),
    "pages.26.note": ("No site of its own found on 2026-12-23. Only third-party database profiles.",
                      "No site of its own found on 23 Dec 2026. Only third-party database profiles."),
}
# New fields on rounds and events. They add display notes and change none of the original ones.
ADDED = {"id", "types", *SOMETIMES}
LEFT_OUT = {*SOMETIMES, "total_note", "facts_as_of"}
# New fields on ventures, for the filters. They can name a source added since, so they are undone too.
ADDED_TO_VENTURES = ("ai_source", "overseas")
# What a person recorded is not a calculation, and must be able to change.
RECORDED = {"human_checked"}


def differences(theirs, ours, path=""):
    if isinstance(theirs, dict) and isinstance(ours, dict):
        for key in (theirs.keys() | ours.keys()) - RECORDED:
            if key not in theirs and key in ADDED:
                continue
            yield from differences(theirs.get(key, "missing"), ours.get(key, "missing"), f"{path}.{key}")
    elif isinstance(theirs, list) and isinstance(ours, list):
        if len(theirs) != len(ours):
            yield path.strip("."), (len(theirs), len(ours))
        for n, (a, b) in enumerate(zip(theirs, ours)):
            named = isinstance(a, dict) and path == ".ventures"
            yield from differences(a, b, f"{path}.{a['id'] if named else n}")
    elif theirs != ours:
        yield path.strip("."), (theirs, ours)


def as_first_given(data, corrected=None, added=None, taken_out=None):
    """A copy of the facts with every listed change undone."""
    corrected = CORRECTED if corrected is None else corrected
    added = ADDED_SINCE if added is None else added
    taken_out = TAKEN_OUT if taken_out is None else taken_out
    data = copy.deepcopy(data)
    data["ventures"] = [v for v in data["ventures"] if v["id"] not in added]
    data["sources"] = {k: s for k, s in data["sources"].items() if k not in added}
    for v in data["ventures"]:
        for field in ADDED_TO_VENTURES:
            v.pop(field, None)
        for part in ("rounds", "events"):
            v[part] = [f for f in v[part] if f["id"] not in added]
    for where, place, entry, _why in reversed(taken_out):
        venture, _, part = where.rpartition(" ")
        holder = next(v for v in data["ventures"] if v["id"] == venture) if venture else data
        if isinstance(holder[part], dict):
            holder[part][place] = copy.deepcopy(entry)
        else:
            holder[part].insert(place, copy.deepcopy(entry))
    ventures = {v["id"]: v for v in data["ventures"]}
    facts = {f["id"]: f for v in data["ventures"] for f in v["rounds"] + v["events"]}
    rates = {f"{money}-{year}": rate for money, years in data["currency_rates"].items() for year, rate in years.items()}
    known = {**data["sources"], **ventures, **facts, **rates, "collection": data["collection"], "facts_as_of": data}
    for change in reversed(corrected):  # the newest first, in case one fact was corrected twice
        holder, field = known[change["id"]], change["field"]
        assert holder.get(field) == change["now"], f"{change['id']}: {field} is {holder.get(field)}, not {change['now']}"
        holder[field] = change["was"]
        if change["was"] is None and field in LEFT_OUT:
            del holder[field]  # these are left out when there is nothing to say
    for v in data["ventures"]:
        v["rounds"].sort(key=lambda r: as_day(r["date"]))  # a corrected date can move a round or an event
        v["events"].sort(key=lambda e: as_day(e["date"]) if e["date"] else date.min)
    if any(change["field"] == "venture_order" for change in corrected):
        order = data["collection"]["venture_order"]
        data["ventures"].sort(key=lambda v: order.index(v["id"]))
    return data


def first_given():
    """The original facts. For tests that count or name them, so that a later correction doesn't break those tests."""
    return as_first_given(load())


def differences_from_reference(data, **changes):
    return dict(differences(read_json(REFERENCE), work_out(as_first_given(data, **changes))))


def test_every_number_matches_the_reference():
    assert differences_from_reference(load()) == EXPECTED


def test_no_expected_difference_is_a_number():
    assert all(isinstance(new, str) or new is None for _, new in EXPECTED.values())


def test_every_change_gives_a_reason():
    assert all(change["why"] for change in CORRECTED)
    assert all(why for *_, why in TAKEN_OUT)


NOTHING = {"corrected": [], "added": [], "taken_out": []}


def test_a_corrected_amount_is_one_change_however_many_numbers_it_moves():
    data = first_given()
    supie = next(v for v in data["ventures"] if v["id"] == "supie")
    r, was = supie["rounds"][0], supie["rounds"][0]["usd_m"]
    r["usd_m"] = was + 1
    assert len(differences_from_reference(data, **NOTHING)) > 5  # its total, its line, and matches on other pages
    fixed = [{"id": r["id"], "field": "usd_m", "was": was, "now": was + 1, "why": "A test"}]
    assert differences_from_reference(data, **{**NOTHING, "corrected": fixed}) == EXPECTED
    r["usd_m"] = was + 2
    with pytest.raises(AssertionError, match="usd_m is"):  # the list must say what the file says
        differences_from_reference(data, **{**NOTHING, "corrected": fixed})


def test_later_facts_and_ventures_can_be_added_and_taken_out():
    data = first_given()
    data["facts_as_of"] = "2027-02-01"
    data["ventures"].insert(3, {**copy.deepcopy(data["ventures"][0]), "id": "new-one"})
    winely = next(v for v in data["ventures"] if v["id"] == "winely")
    winely["rounds"].append({**winely["rounds"][0], "id": "winely-r2", "date": "2022-01-01"})
    gone = data["ventures"][0]["rounds"].pop(2)
    venture = data["ventures"].pop(10)  # one place further on, because of the added one
    source = data["sources"].pop("wine-g")
    changes = {"corrected": [{"id": "facts_as_of", "field": "facts_as_of", "was": "2026-12-23", "now": "2027-02-01", "why": "x"}],
               "added": ["new-one", "winely-r2"], "taken_out": [("halter rounds", 2, gone, "x"), ("ventures", 9, venture, "x"), ("sources", "wine-g", source, "x")]}
    assert differences_from_reference(data, **changes) == EXPECTED


def test_a_venture_can_have_its_own_later_date():
    data = first_given()
    halter = next(v for v in data["ventures"] if v["id"] == "halter")
    assert "facts_as_of" not in halter
    halter["facts_as_of"] = "2027-01-05"
    assert differences_from_reference(data, **NOTHING) != EXPECTED  # it can't change without being listed
    dated = [{"id": "halter", "field": "facts_as_of", "was": None, "now": "2027-01-05", "why": "x"}]
    assert differences_from_reference(data, **{**NOTHING, "corrected": dated}) == EXPECTED


def test_the_comparison_can_fail():
    ours = work_out(first_given())
    ours["ventures"][0]["curve"][3][1] += 0.01
    assert "ventures.halter.curve.3.1" in dict(differences(read_json(REFERENCE), ours))
