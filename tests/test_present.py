"""The words and positions the site shows, on invented ventures."""
import pytest

from histories.dates import in_words
from histories.files import load
from histories.present import (across, as_reported, dot_size, exchange, furthest_stage, hedge, millions, money,
                               months_in_words, phone_name, place, plain, short_name, site, timeline_end, total)
from tests.invented import dataset, event, round_, venture
from tests.test_reference import first_given


@pytest.mark.parametrize("n, words", [(0.53, "0.53m"), (3.957, "3.96m"), (5, "5m"), (22.4, "22.4m"), (96.63, "96.6m"),
                                      (184.8, "185m"), (99.96, "100m"), (1702, "1.7b"), (9700, "9.7b"), (1000, "1b")])
def test_millions(n, words):
    assert millions(n) == words


def test_unknown_is_never_zero():
    assert money(None, None) == "Not disclosed"
    assert total(0, "at least") == "Not known"
    v = site(dataset(venture("kite", [round_("a", "2020-01-01", "Seed")])))["ventures"][0]
    assert v["total"] == "Not known"
    assert v["total_usd_m"] is None
    assert v["rounds"][0]["running_usd_m"] is None
    assert v["rounds"][0]["running"] == "Not known"


def test_total_words():
    assert total(659.21, hedge(True, True)) == "At least about US$659m"
    assert total(659.21, hedge(True, False)) == "At least US$659m"
    assert total(1702, hedge(False, False)) == "US$1.7b"


@pytest.mark.parametrize("months, words", [(0.8, "1 month"), (4.3, "4 months"), (17.9, "18 months"), (18, "1.5 years"),
                                           (24, "2 years"), (61.1, "5.1 years")])
def test_months_in_words(months, words):
    assert months_in_words(months) == words


def test_timeline_positions():
    # The timeline is 13 years long, from the start of 2014 to the start of 2027.
    assert across("2014-01-01", 2027) == 0
    assert across("2020-07-01", 2027) == round((6 + 182 / 366) / 13 * 100, 2)  # 1 July is day 183 of a leap year
    assert across("2020", 2027) == across("2020-07-01", 2027)  # a year alone is 1 July
    assert across("2020-03", 2027) == across("2020-03-15", 2027)


def test_the_timeline_reaches_the_latest_facts_date_of_any_venture():
    a, b = (venture(n, [round_(f"{n}-r1", "2020-01-01", "Seed", 1)]) for n in ("a", "b"))
    before = site(dataset(a, b))["ventures"]
    assert before[0]["line"]["to"] < 100
    b["facts_as_of"] = "2025-01-02"
    after = site(dataset(a, b))["ventures"]
    assert after[0]["line"]["to"] < after[1]["line"]["to"] < 100
    assert after[0]["line"]["from"] < before[0]["line"]["from"]  # every startup shares the longer timeline


def test_places():
    v = {"country": "NZ", "city": "Napier"}
    assert place(v) == "Napier, New Zealand"
    assert place({**v, "city": "New Zealand"}) == "New Zealand"
    assert place({**v, "city": "Founded in NZ, moving to Austin"}) == "Founded in NZ, moving to Austin"
    assert place({"country": "AU", "city": "Sydney"}) == "Sydney, Australia"
    shown = {v["id"]: v["place"] for v in site(first_given())["ventures"]}
    assert shown["count"] == "Wellington, New Zealand, and Seattle, US"
    assert shown["nyriad"] == "Cambridge, New Zealand, then California, US"


def test_names():
    assert [short_name(n) for n in ("First AML", "Dawn Aerospace", "Crimson Education")] == \
           ["First AML", "Dawn Aerospace", "Crimson"]
    assert [phone_name(n) for n in ("First AML", "Dawn Aerospace")] == ["First AML", "Dawn"]
    assert plain("Matū") == "matu"


def test_the_page_says_where_the_facts_come_from():
    data = dataset(venture("kite", [round_("a", "2020-01-01", "Seed", 1), round_("b", "2021-01-01", "Series A", 1)]))
    assert site(data)["sourced"] == "All 2 rounds and events link to the public reports behind them."


def test_orders():
    big_old = venture("big", [round_("a", "2020-01-01", "Seed", 9)])
    small_new = venture("small", [round_("b", "2022-01-01", "Seed", 1)])
    silent = venture("silent", [round_("c", "2021", "Seed")])
    assert site(dataset(small_new, silent, big_old))["orders"] == {
        "group": ["small", "silent", "big"], "raised": ["big", "small", "silent"], "recent": ["small", "silent", "big"]}


def test_undated_event_says_so():
    v = venture("kite", [round_("a", "2020-01-01", "Seed", 1)], [event("e", None, ["funding"])])
    assert site(dataset(v))["ventures"][0]["events"][0]["date"] == "Date not found"


def test_real_site_says_nothing_is_zero_and_carries_the_fixed_date():
    s = site(load())
    assert s["facts_as_of"] == in_words(load()["facts_as_of"], long=True)
    opum = next(v for v in s["ventures"] if v["id"] == "opum")
    assert opum["total"] == "Not known"
    for v in s["ventures"]:
        assert v["total_usd_m"] != 0
        assert all(r["running_usd_m"] != 0 for r in v["rounds"])
        assert 0 <= v["line"]["from"] <= v["line"]["to"] <= 100


def view(*ventures, **more):
    return site(dataset(*ventures, **more))["ventures"][0]


def test_look_alike_wording():
    old = venture("old", [round_("a", "2020-01-01", "Seed", 2)])
    ended = venture("ended", [round_("b", "2020-01-01", "Seed", 4, "NZD", 2.6, "converted")],
                    [event("e", "2022-05-06", ["receivership"], "Receivers appointed. More detail."),
                     event("f", "2023-01-01", ["liquidation"], "Liquidators appointed.")],
                    group="stopped", stopped_on="2022-05-06")
    going = venture("going", [round_("c", "2020-01-01", "Seed", 9), round_("d", "2021", "Series A")])
    v = view(old, ended, going)["look_alikes"]
    assert v["basis"] == ("Matched on known money raised in the 2 years after the first known round (Old: US$2m). "
                          "Size only, not industry.")
    assert v["caution"] == "This says nothing about how any of them will do."
    assert v["ventures"] == [
        # The date belongs to the receivership, not to the liquidation that came later.
        {"id": "ended", "name": "Ended", "industry": "Toys", "raised": "about US$2.6m at that point", "stopped": True,
         "outcome": "Receivers appointed, 6 May 2022"},
        {"id": "going", "name": "Going", "industry": "Toys", "raised": "at least US$9m at that point", "stopped": False,
         "outcome": "Latest known round: Series A, 2021"}]


# Labels about how a venture ended -------------------------------------------------------------------

def test_how_each_of_the_ten_ended_never_joins_a_date_to_a_later_step():
    status = {v["id"]: v["status"] for v in site(load())["ventures"]}  # the stored words were corrected later
    ended = {v["id"]: (v["closing"]["figure"], v["closing"]["text"], status[v["id"]])
             for v in site(first_given())["ventures"] if v["stopped"]}
    assert ended == {
        "supie": ("First known round to closing", "Stopped trading, 30 Oct 2023", "Entered liquidation"),
        "sunfed": ("First known round to reported closing", "Closure reported, 9 Apr 2024", "Closure reported"),
        "ubco": ("First known round to receivership", "Receivers appointed, 17 Jan 2025", "Receivership, then sold"),
        "winely": ("First known round to liquidation",
                   "Shareholders appointed liquidators by special resolution, 17 Nov 2025", "Entered liquidation"),
        "opum": ("First known round to receivership", "Receivers appointed, 25 Jul 2023", "Entered liquidation"),
        "futureverse": ("First known round to receivership and administration",
                        "Receivers and administrators appointed, 30 Sep 2025", "Entered liquidation"),
        "nyriad": ("First known round to reported closing", "Winding down reported, 9 Jul 2024", "Winding down reported"),
        "argo-navis": ("First known round to liquidation", "Shareholders appointed a liquidator, 5 Dec 2023",
                       "Entered liquidation"),
        "upstream": ("First known round to reported liquidation",
                     "Liquidation reported after a shareholder vote, 2 Sep 2025", "Entered liquidation"),
        "nanolayr": ("First known round to reported administration", "Voluntary administration reported, 2 Oct 2025",
                     "Assets sold, returned to its directors"),
    }


def test_hover_text_for_a_closing():
    ended = venture("ended", [round_("a", "2020-01-01", "Seed", 4)], [event("e", "2022-05", ["closure"], "Closed.")],
                    group="stopped", stopped_on="2022-05")
    assert view(ended)["closing"]["tip"] == "Closed, May 2022."


def test_status_never_says_more_than_the_sources():
    first = {v["id"]: v["status"] for v in site(first_given())["ventures"]}
    assert first["first-aml"] == "Active. Last report found: Nov 2021"
    status = {v["id"]: v["status"] for v in site(load())["ventures"]}
    assert status["heidi"] == "Active"
    assert not {"Liquidated", "Wound down", "Closed", "Active, cut staff"} & set(status.values())


# 'About', 'at least' and 'roughly' ------------------------------------------------------------------

NZ = dict(currency="NZD", usd=6.5, basis="converted")


def test_a_full_round_in_words():
    r = view(venture("kite", [
        round_("a", "2020-01-01", "Seed", 10, **NZ, lead="Ann", lead_note="not as lead", valuation_m=40,
               valuation_currency="AUD", valuation_is_minimum=True, valuation_currency_assumed=True),
        round_("b", "2021-01-01", "Series A"),
        round_("c", "2022-01-01", "Series B", 5, counts_in_total=False, note="Part of another.")]))["rounds"]
    assert (r[0]["amount"], r[0]["usd"], r[0]["value"]) == ("NZ$10m", "about US$6.5m", "Above A$40m, currency assumed")
    assert r[0]["lead"] == "Ann (not as lead)"
    assert [x["disclosed"] for x in r] == [True, False, True]
    assert [x["counted"] for x in r] == [True, True, False]
    assert r[1]["amount"] == "Not disclosed"
    assert [x["running"] for x in r] == ["at least about US$6.5m"] * 3  # an amount is missing from the total


def test_about_only_from_the_first_converted_amount_on():
    v = view(venture("kite", [round_("a", "2020-01-01", "Seed", 1), round_("b", "2020-06-01", "Series A", 10, **NZ)]))
    assert [r["running"] for r in v["rounds"]] == ["US$1m", "about US$7.5m"]
    assert (v["total"], v["total_words"], v["total_amount"]) == ("About US$7.5m", "About", "US$7.5m")


def test_money_that_may_be_counted_twice_is_never_called_a_minimum():
    v = view(venture("kite", [round_("a", "2020-01-01", "Seed"),
                              round_("b", "2021-06-21", "Convertible note", 10, may_be_in_a_later_round=True),
                              round_("c", "2022-01-01", "Series B", 20)]))
    assert v["total"] == "About US$30m"
    assert v["total_note"] == "May count US$10m twice. See the June 2021 round."


def test_an_unconfirmed_lead_is_left_out_of_the_list_of_leads():
    v = view(venture("kite", [round_("a", "2020-01-01", "Seed", 1, lead="Ann", lead_note="not as lead"),
                              round_("b", "2021-01-01", "Series A", 1, lead="Bo")]))
    assert v["leads"] == "Bo"
    assert "ann" in v["search"]


def test_roughly_when_only_a_year_is_known():
    v = view(venture("kite", [round_("a", "2020", "Seed", 1), round_("b", "2021-07-01", "Series A", 1),
                              round_("c", "2022-07-01", "Series B", 1)]))
    assert v["gaps"]["Seed to A"] == {"months": 12.0, "text": "roughly 12 mo"}
    assert v["gaps"]["Series A to B"]["text"] == "12 mo"
    assert v["gaps"]["Series B to C"] == {"months": None, "text": "No Series C found"}
    assert v["followed"] == "Roughly 3.5 years"
    assert v["rounds"][1]["years"] == "roughly 1"


# The trust notes ------------------------------------------------------------------------------------

def test_the_last_running_total_says_the_same_as_the_total():
    """Otherwise one page gives two versions of one sum, and the chart's table gives the less careful one."""
    for v in site(load())["ventures"]:
        words = (v["total_words"] or "").lower()
        for r in v["rounds"]:
            if r["running_usd_m"]:
                assert r["running"].startswith("at least") == words.startswith("at least"), r["id"]
        if v["total_usd_m"]:
            assert v["rounds"][-1]["running"].split("US$")[0].strip() == words, v["id"]


def test_the_first_round_is_exactly_at_the_start():
    v = view(venture("kite", [round_("a", "2018", "Seed", 1), round_("b", "2021", "Series A", 1)]))
    assert [r["years"] for r in v["rounds"]] == ["0", "roughly 3"]


def test_an_investor_who_led_twice_is_listed_once():
    r = [round_("a", "2020-01-01", "Seed", 1, lead="Kea Fund"),
         round_("b", "2021-01-01", "Series A", 1, lead="Tui Capital, Moa and Kea Fund")]
    assert view(venture("kite", r))["leads"] == "Kea Fund, Tui Capital, Moa"


def test_every_note_gap_and_founding_source_reaches_the_site():
    data = load()
    s = site(data)
    assert s["caveats"] == data["collection"]["caveats"] and len(s["caveats"]) > 5
    for raw, v in zip(data["ventures"], s["ventures"]):
        assert (raw["id"], raw["conflicts"], raw["unknown"]) == (v["id"], v["conflicts"], v["unknown"])
        assert (raw["founded"], raw["founded_sources"]) == (v["founded"], v["founded_sources"])
        assert [r["note"] for r in raw["rounds"]] == [r["note"] for r in v["rounds"]]
        assert [e["text"] for e in raw["events"]] == [e["text"] for e in v["events"]]
        assert v["latest_round"] == v["rounds"][-1] and v["first_round"] == v["rounds"][0]


def test_every_checked_mark_follows_what_a_person_recorded():
    data = load()
    facts = [f for v in data["ventures"] for f in v["rounds"] + v["events"]]
    for n, f in enumerate(facts):
        f["human_checked"] = n % 2 == 0
    shown = [f for v in site(data)["ventures"] for f in v["rounds"] + v["events"]]
    assert {f["id"]: f["checked"] for f in shown} == {f["id"]: f["human_checked"] for f in facts}


def test_dots_grow_slowly_and_stay_within_limits():
    assert dot_size(1.12) == 7.3
    assert dot_size(0.01) == 6 and dot_size(5000) == 26
    assert dot_size(None) == 8


def test_a_closed_ventures_line_ends_when_it_closed():
    v = view(venture("kite", [round_("a", "2020-01-01", "Seed", 1)], [event("e", "2021-01-01", ["liquidation"])],
                     group="stopped", stopped_on="2021-01-01"))
    assert v["months"] == 12.0
    assert v["line"]["to"] == across("2021-01-01", timeline_end("2024-01-01"))  # the date these invented facts are from


def test_the_introduction_says_how_the_list_was_picked_with_the_true_counts():
    data = first_given()
    s = site(data)
    assert s["introduction"] == "35 real New Zealand and Australian ventures, picked by hand."
    assert s["selection"].startswith("All 7 Australian ones reached Series C, and all 10 that closed")
    next(v for v in data["ventures"] if v["id"] == "heidi")["group"] = "growing"
    next(v for v in data["ventures"] if v["id"] == "winely")["country"] = "AU"
    assert site(data)["selection"].startswith("6 of the 8 Australian ones reached Series C, and 9 of the 10 that closed")
    assert site(dataset(venture("kite", [round_("a", "2020-01-01", "Seed", 1)])))["selection"] == "So this can’t show success rates."


# What the list can be filtered by -------------------------------------------------------------------

@pytest.mark.parametrize("labels, stage", [
    (["Pre-seed"], "Pre-seed"), (["Pre-seed", "Seed extension"], "Seed"), (["Seed", "Series A extension"], "Series A"),
    (["Series B first money", "Series A"], "Series B"), (["Series C"], "Series C or later"), (["Series H"], "Series C or later"),
    (["Seed", "Pre-Series A"], "Seed"), (["Post-seed", "Funding round"], "No stage named"),
])
def test_the_furthest_stage_named(labels, stage):
    assert furthest_stage([{"label": x} for x in labels]) == stage


def test_filters_count_what_they_leave():
    going = venture("kite", [round_("a", "2020-01-01", "Seed", 1)], ai_source="s1", overseas={"text": "Based in Paris", "source": "s1"})
    closed = venture("reel", [round_("b", "2020-01-01", "Series A", 1)], [event("e", "2021-01-01", ["liquidation"])],
                     group="stopped", stopped_on="2021-01-01", country="AU")
    s = site(dataset(going, closed))
    assert [(c["name"], c["count"]) for c in s["filters"]["where"]] == [
        ("New Zealand", 1), ("Australia", 1), ("Moved or based overseas", 1)]
    assert [(c["name"], c["count"]) for c in s["filters"]["area"]] == [("AI", 1), ("Things", 2)]
    assert [(c["name"], c["count"]) for c in s["filters"]["stage"]] == [("Seed", 1), ("Series A", 1)]
    assert [c["count"] for c in s["filters"]["state"]] == [1, 1]
    for name, field in (("where", "where"), ("area", "areas"), ("stage", "stage"), ("state", "state")):
        for c in s["filters"][name]:
            assert sum(c["id"] in v[field] if isinstance(v[field], list) else c["id"] == v[field] for v in s["ventures"]) == c["count"]


# The original amounts beside the US dollars ---------------------------------------------------------

def test_the_total_in_the_currencies_the_reports_gave():
    a = round_("a", "2020-01-01", "Seed", 1.5, "NZD", 1, "converted")
    b = round_("b", "2020-01-02", "Series A", 2, "NZD", 1.3, "converted")
    usd, bare = round_("c", "2020-01-03", "Series B", 10), round_("d", "2020-01-04", "Series C", 4, "not stated")
    again = round_("e", "2020-01-05", "Series C", 99, counts_in_total=False)
    assert as_reported([a, b, usd, bare, again]) == "NZ$3.5m + US$10m + $4m, currency not stated"
    assert as_reported([usd]) is None  # it would only repeat the total
    assert as_reported([round_("f", "2020-01-01", "Seed")]) is None


def test_how_the_us_dollars_were_worked_out():
    yearly = {"NZD": {"2020": {"rate": 0.65, "basis": "average of the year"}}}
    converted = round_("a", "2020-01-01", "Seed", 1, "NZD", 0.67, "converted", usd_rate=0.67, usd_rate_from="European Central Bank")
    assert exchange(converted, yearly) == "NZ$1 = US$0.6700, European Central Bank, latest rate by that day"
    assert exchange(round_("a", "2020", "Seed", 1, "NZD", 0.65, "converted"), yearly) == "NZ$1 = US$0.6500, average of the year 2020"
    assert exchange(round_("a", "2020", "Seed", 1, "NZD", 0.65), yearly) == "US dollars given in a report"
    assert exchange(round_("a", "2020", "Seed", 1), yearly) is None
    assert exchange(round_("a", "2020", "Seed", 1, "not stated"), yearly) is None


def test_the_timeline_still_fits_after_new_year():
    s = site(dataset(venture("kite", [round_("a", "2020-01-01", "Seed", 1)]), as_of="2027-01-20"))
    assert s["ventures"][0]["line"]["to"] < 100
    assert s["timeline"][-1]["year"] == 2026


# Amounts printed only as $, and facts dates ---------------------------------------------------------

def bare(id, date, label, amount):
    return {**round_(id, date, label, amount, "not stated"), "usd_m": None, "usd_basis": None}


def test_an_amount_with_no_stated_currency_says_so_and_is_never_shown_as_us_dollars():
    v = view(venture("kite", [bare("a", "2020-01-01", "Seed", 2.7), round_("b", "2021-01-01", "Series A", 5)], total_is_minimum=True))
    first = v["rounds"][0]
    assert (first["amount"], first["usd"], first["disclosed"]) == ("$2.7m, currency not stated", None, False)
    assert (v["total"], v["no_line"]) == ("At least US$5m", None)
    assert v["total_note"] == "Leaves out money reported only as $, because it doesn’t say which dollars."


def test_a_venture_with_nothing_to_draw_says_which_kind_of_gap_it_is():
    assert "print only $" in view(venture("kite", [bare("a", "2020-01-01", "Seed", 2.7)], total_is_minimum=True))["no_line"]
    assert "not disclosed" in view(venture("kite", [round_("a", "2020-01-01", "Seed")]))["no_line"]


def test_the_site_says_which_facts_have_which_date():
    a, b, c = (venture(i, [round_(i + "-r1", "2020-01-01", "Seed", 1)]) for i in ("ann", "bo", "cy"))
    assert site(dataset(a, b, c))["facts_dates"] == "Facts as of 1 January 2024."
    b["facts_as_of"] = "2024-01-05"
    s = site(dataset(a, b, c))
    assert s["facts_dates"] == "Facts as of 1 January 2024, or 5 January 2024 for Bo, added later."
    assert [v["facts_as_of"] for v in s["ventures"]] == ["1 January 2024", "5 January 2024", "1 January 2024"]
    c["facts_as_of"] = "2024-01-05"
    assert site(dataset(a, b, c))["facts_dates"] == "Facts as of 1 January 2024, or 5 January 2024 for the 2 ventures added later."
    c["facts_as_of"] = "2024-01-07"
    assert site(dataset(a, b, c))["facts_dates"] == "Facts as of 1 January 2024, or 5 January 2024 to 7 January 2024 for the 2 ventures added later."
