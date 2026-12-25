"""Calculations on small invented ventures. Every expected answer was worked out by hand, as shown."""
from histories.calculate import (latest_value, middle_values, raised_by, running_total, stage,
                                 time_between_rounds, work_out)
from tests.invented import dataset, event, round_, venture


def result(id, *ventures, **more):
    out = work_out(dataset(*ventures, **more))
    return next(v for v in out["ventures"] if v["id"] == id)


# Dates and running totals ---------------------------------------------------------------------------

def test_running_total_with_day_month_and_year_dates():
    rounds = [round_("a", "2020-01-01", "Seed", 2),
              round_("b", "2021", "Series A", 3),       # 1 July 2021: 366 + 181 = 547 days / 30.4375 = 17.97
              round_("c", "2022-06", "Series B", 5)]    # 15 June 2022: 366 + 365 + 165 = 896 days = 29.44
    assert running_total(rounds) == [[0.0, 2], [18.0, 5], [29.4, 10]]


def test_undisclosed_amount_leaves_the_line_flat_and_the_total_a_minimum():
    v = result("kite", venture("kite", [round_("a", "2020-01-01", "Seed", 2),
                                        round_("b", "2021-01-01", "Series A"),     # 366 days = 12.02
                                        round_("c", "2022-01-01", "Series B", 4)]))  # 731 days = 24.02
    assert v["curve"] == [[0.0, 2], [12.0, 2], [24.0, 6]]
    assert v["total_usd_m"] == 6
    assert v["total_is_minimum"] is True


def test_round_not_counted_stays_out_of_the_total_and_the_line():
    v = result("kite", venture("kite", [round_("a", "2020-01-01", "Seed", 2),
                                        round_("b", "2021-01-01", "Series B first money", 10, counts_in_total=False),
                                        round_("c", "2022-01-01", "Series B", 20)]))
    assert v["curve"] == [[0.0, 2], [12.0, 2], [24.0, 22]]  # not 32
    assert v["total_usd_m"] == 22
    assert len(v["rounds"]) == 3  # still listed


# How long each venture was followed -----------------------------------------------------------------

def test_one_round_venture_runs_to_the_facts_date():
    v = result("kite", venture("kite", [round_("a", "2023-01-01", "Seed", 2)]), as_of="2024-01-01")
    assert v["curve"] == [[0.0, 2]]
    assert v["end"] == 12.0  # 365 days / 30.4375 = 11.99
    assert v["gaps"] == {}


def test_stopped_venture_ends_when_it_stopped_not_at_the_facts_date():
    v = result("drum", venture("drum", [round_("a", "2020-01-01", "Seed", 2)],
                               [event("e", "2021-07-01", ["liquidation"])], group="stopped", stopped_on="2021-07-01"))
    assert v["end"] == 18.0  # 547 days, although the facts run to 2024
    assert v["stop"] == "2021-07-01"


def test_stop_date_known_only_to_the_month():
    v = result("drum", venture("drum", [round_("a", "2020-01-15", "Seed", 2)],
                               [event("e", "2021-01", ["closure"])], group="stopped", stopped_on="2021-01"))
    assert v["end"] == 12.0  # 15 January 2020 to 15 January 2021: 366 days = 12.02


# Time between rounds --------------------------------------------------------------------------------

def test_time_between_rounds_uses_the_first_round_with_each_label():
    rounds = [round_("a", "2020-01-01", "Seed", 1),
              round_("b", "2021-01-01", "Series A", 1),            # 366 days = 12.0
              round_("c", "2021-06-01", "Series A top-up", 1),     # ignored, Series A already started
              round_("d", "2023-01-01", "Series B first money", 1),  # 730 days = 23.98
              round_("e", "2023-06-01", "Series B", 1)]
    assert time_between_rounds(rounds) == {"Seed to A": 12.0, "Series A to B": 24.0}


def test_a_missing_stage_gives_no_time():
    rounds = [round_("a", "2020-01-01", "Seed", 1), round_("b", "2023-01-01", "Series B", 1)]
    assert time_between_rounds(rounds) == {}


def test_stage_names():
    assert [stage(x) for x in ("Series B extension", "Series B final", "Pre-Series A", "Seed")] == \
           ["Series B", "Series B", "Pre-Series A", "Seed"]


def test_middle_values():
    gaps = [{"Seed to A": 10.0}, {"Seed to A": 13.0}, {"Seed to A": 30.0, "Series A to B": 20.0},
            {"Series A to B": 25.0}, {}]
    assert middle_values(gaps) == {
        "Seed to A": {"median": 13, "n": 3},       # 10, 13, 30
        "Series A to B": {"median": 22, "n": 2},   # halfway between 20 and 25 is 22.5, which Python rounds to 22
        "Series B to C": {"median": None, "n": 0}}


# Look-alikes ----------------------------------------------------------------------------------------

def test_money_raised_by_a_month():
    points = [[0.0, 2], [18.0, 5], [29.4, 10]]
    assert [raised_by(points, m) for m in (0, 17.9, 18, 24, 100)] == [2, 2, 5, 5, 10]
    assert raised_by([[0.0, 0], [6.0, 3]], 5) == 0


def one_round(id, usd, date="2020-01-01", **more):
    return venture(id, [round_(id + "1", date, "Seed", usd)], **more)


def test_look_alikes_are_the_three_closest_by_ratio():
    v = result("kite", one_round("kite", 4),
               one_round("half", 2),       # half as much:   |ln 0.5|  = 0.69
               one_round("triple", 12),    # three times:    |ln 3|    = 1.10
               one_round("nearly", 5),     # a quarter more: |ln 1.25| = 0.22
               one_round("huge", 400))     # 100 times:      |ln 100|  = 4.61
    assert [s["id"] for s in v["similar"]] == ["nearly", "half", "triple"]
    assert v["similar"][0] == {"id": "nearly", "usd": 5, "industry": "Toys"}
    assert (v["similar_months"], v["similar_own"]) == (24, 4)


def test_young_venture_is_matched_at_its_own_age():
    young = one_round("kite", 4, date="2023-07-01")  # 184 days before the facts date = 6.0 months
    grew = venture("grew", [round_("g1", "2020-01-01", "Seed", 4), round_("g2", "2021-01-01", "Series A", 90)])
    v = result("kite", young, grew)
    assert v["similar_months"] == 6
    assert v["similar"] == [{"id": "grew", "usd": 4, "industry": "Toys"}]  # not 94


def test_look_alike_must_be_followed_a_year_longer_or_have_stopped():
    me = one_round("kite", 4)                                   # matched at month 24
    too_new = one_round("new", 4, date="2021-06-01")            # 944 days = 31.0 months, under 36
    old_enough = one_round("old", 9, date="2020-12-01")         # 1126 days = 37.0 months
    ended = one_round("ended", 30, date="2021-06-01", group="stopped", stopped_on="2022-01-01")
    v = result("kite", me, too_new, old_enough, ended)
    assert [s["id"] for s in v["similar"]] == ["old", "ended"]


def test_missing_early_rounds_and_unknown_money_are_never_matched():
    me = one_round("kite", 4)
    patchy = one_round("patchy", 4, early_rounds_missing=True)
    silent = venture("silent", [round_("s1", "2020-01-01", "Seed")])
    assert result("kite", me, patchy, silent)["similar"] == []
    assert result("patchy", me, patchy, silent)["similar"] == []
    assert result("silent", me, patchy, silent)["similar"] == []
    assert "similar_own" not in result("silent", me, patchy, silent)


def test_equal_matches_are_listed_in_a_fixed_order():
    v = result("kite", one_round("kite", 4), one_round("b", 8), one_round("a", 2))
    assert [s["id"] for s in v["similar"]] == ["a", "b"]


# Value ----------------------------------------------------------------------------------------------

def test_latest_value_is_the_last_round_that_gives_one():
    rounds = [round_("a", "2020-01-01", "Seed", 1, valuation_m=10, valuation_currency="NZD"),
              round_("b", "2021-01-01", "Series A", 1, valuation_m=50, valuation_currency="USD",
                     valuation_is_minimum=True),
              round_("c", "2022-01-01", "Series B", 1)]
    assert latest_value(rounds) == {"m": 50, "c": "USD", "min": True, "date": "2021-01-01"}
    assert latest_value(rounds[2:]) is None


def test_todays_date_is_never_used():
    kite = one_round("kite", 4)
    assert result("kite", kite, as_of="2022-01-01")["end"] == 24.0  # 731 days
    assert result("kite", kite, as_of="2023-01-01")["end"] == 36.0  # 1096 days


def test_an_amount_with_no_stated_currency_adds_nothing():
    v = result("kite", venture("kite", [round_("a", "2020-01-01", "Seed", 2),
                                        {**round_("b", "2021-01-01", "Series A", 9, "not stated"), "usd_m": None, "usd_basis": None}],
                               total_is_minimum=True))
    assert v["curve"] == [[0.0, 2], [12.0, 2]]  # not 11


def test_a_venture_added_later_is_followed_to_its_own_date():
    later = venture("kite", [round_("a", "2023-01-01", "Seed", 2)], facts_as_of="2024-07-01")
    assert result("kite", later, as_of="2024-01-01")["end"] == 18.0  # 547 days, not 365
