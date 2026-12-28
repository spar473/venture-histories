"""The data check must pass good data and fail each kind of bad data."""
import shutil
from copy import deepcopy

import pytest

from histories import build, check
from histories.files import ROOT, BadFile, load, read_json, write_json
from tests.invented import dataset, event, round_, venture


@pytest.fixture
def good():
    kite = venture("kite", [round_("kite-r1", "2020-03-01", "Seed", 2, "NZD", 1.3, "converted", usd_rate=0.65,
                                   usd_rate_from="Reserve Bank of New Zealand"),
                            round_("kite-r2", "2021", "Series A")],
                   [event("kite-e1", None, ["funding"])])
    drum = venture("drum", [round_("drum-r1", "2020-01-01", "Seed", 1)],
                   [event("drum-e1", "2022-05-06", ["liquidation"])], group="stopped", stopped_on="2022-05-06")
    return dataset(kite, drum)


def test_good_data_passes(good):
    assert check.problems(good) == []


def test_the_real_data_passes():
    assert check.problems(load()) == []


def fails(data, *words):
    found = check.problems(data)
    assert found, "the check passed bad data"
    assert any(all(w in line for w in words) for line in found), found


def first(data, kind="rounds"):
    return data["ventures"][0][kind][0]


@pytest.mark.parametrize("kind", ["rounds", "events"])
def test_no_source(good, kind):
    first(good, kind)["sources"] = []
    fails(good, "sources")


@pytest.mark.parametrize("kind", ["rounds", "events"])
def test_source_that_does_not_exist(good, kind):
    first(good, kind)["sources"] = ["nope"]
    fails(good, "'nope' does not exist")


@pytest.mark.parametrize("bad", ["2020-3-1", "2020-02-30", "2020-13", "March 2020", "20", "", "2020-03-01T00:00"])
def test_badly_formed_round_date(good, bad):
    first(good)["date"] = bad
    fails(good, "kite-r1", "badly formed")
    first(good)["lead"] = "Kea Fund"  # a lead must not turn the sentence into a crash
    fails(good, "kite-r1", "badly formed")


def test_badly_formed_event_date(good):
    good["ventures"][1]["events"][0]["date"] = "06/05/2022"
    fails(good, "drum-e1", "badly formed")


def test_date_precision_must_match(good):
    first(good)["date_precision"] = "month"
    fails(good, "kite-r1", "is a day, not a month")


def test_round_must_have_a_date(good):
    first(good)["date"] = None
    fails(good, "date")


def test_event_may_have_no_date(good):
    assert first(good, "events")["date"] is None
    assert check.problems(good) == []


def test_rounds_out_of_order(good):
    good["ventures"][0]["rounds"].reverse()
    fails(good, "kite", "rounds are out of date order")


def test_order_uses_the_1_july_rule_for_a_year(good):
    # 2020 alone counts as 1 July 2020, which is after 1 March 2020 but before 1 August 2020.
    good["ventures"][0]["rounds"] = [round_("kite-r1", "2020-08-01", "Seed", 1), round_("kite-r2", "2020", "Series A", 1)]
    fails(good, "out of date order")
    good["ventures"][0]["rounds"] = [round_("kite-r1", "2020-03-01", "Seed", 1), round_("kite-r2", "2020", "Series A", 1)]
    good["ventures"][0]["total_is_minimum"] = False
    assert check.problems(good) == []


@pytest.mark.parametrize("late, precision", [("2024-06-01", "day"), ("2024-02", "month"), ("2025", "year")])
def test_date_after_the_facts_date(good, late, precision):
    first(good)["date"], first(good)["date_precision"] = late, precision
    fails(good, "kite-r1", "after the facts-as-of date")
    good["facts_as_of"] = "2025-12-31"
    assert not any("after the facts-as-of date" in line for line in check.problems(good))


def test_no_industry(good):
    del good["ventures"][0]["industry"]
    fails(good, "industry")
    good["ventures"][0]["industry"] = ""
    fails(good, "industry")


def test_every_industry_has_one_area(good):
    good["areas"].append({"name": "Other things", "industries": ["Hats"]})
    fails(good, "'Hats' must be in exactly one area")
    good["areas"] = [{"name": "Things", "industries": ["Toys"]}]
    fails(good, "'Hats' must be in exactly one area")


@pytest.mark.parametrize("fields", [{"ai_source": "s9"}, {"overseas": {"text": "Based in Paris", "source": "s9"}}])
def test_ai_and_overseas_need_a_source(good, fields):
    good["ventures"][0].update(fields)
    fails(good, "source 's9'")


def test_industry_outside_the_list(good):
    good["ventures"][0]["industry"] = "Boats"
    fails(good, "'Boats' is not in the list")


def test_stopped_without_a_date(good):
    good["ventures"][1]["stopped_on"] = None
    fails(good, "drum", "no stopped_on")


def test_stop_date_matches_no_event(good):
    good["ventures"][1]["stopped_on"] = "2022-05-07"
    fails(good, "drum", "matches no sourced closing event")


def test_stop_date_on_an_event_that_is_not_a_closing(good):
    good["ventures"][1]["events"][0]["types"] = ["company_news"]
    fails(good, "matches no sourced closing event")


@pytest.mark.parametrize("kind", ["rounds", "events"])
def test_human_checked_missing(good, kind):
    del first(good, kind)["human_checked"]
    fails(good, "human_checked")


def test_same_id_twice(good):
    good["ventures"][1]["rounds"][0]["id"] = "kite-r1"
    fails(good, "used twice")


def test_conversion_must_follow_the_rate(good):
    first(good)["usd_m"] = 1.4  # NZ$2m at 0.65 is US$1.3m
    fails(good, "kite-r1", "converts to US$1.3m")


def test_a_known_day_uses_that_days_rate(good):
    first(good).update(usd_rate=0.6, usd_m=1.2)
    assert check.problems(good) == []
    first(good)["usd_m"] = 1.3  # right at the yearly rate, wrong at the day's
    fails(good, "kite-r1", "converts to US$1.2m at the day's rate")


def test_a_known_day_needs_that_days_rate(good):
    del first(good)["usd_rate"], first(good)["usd_rate_from"]
    fails(good, "kite-r1", "its day is known, so it needs that day's rate")


def test_an_unknown_day_uses_the_yearly_average(good):
    first(good).update(date="2020", date_precision="year")
    fails(good, "kite-r1", "its day isn't known")
    del first(good)["usd_rate"], first(good)["usd_rate_from"]
    assert check.problems(good) == []
    first(good)["usd_m"] = 1.4
    fails(good, "kite-r1", "converts to US$1.3m at the year's rate")


def test_a_rate_must_name_its_bank(good):
    del first(good)["usd_rate_from"]
    fails(good, "kite-r1", "must both be given")


def test_a_reported_us_dollar_value_has_no_rate(good):
    first(good)["usd_basis"] = "stated"
    fails(good, "kite-r1", "was not converted")


def test_a_days_rate_far_from_the_yearly_one(good):
    first(good).update(usd_rate=0.065, usd_m=0.13)  # one zero too many
    fails(good, "kite-r1", "far from the yearly rate")


def test_a_sale_can_end_a_history(good):
    good["ventures"][1]["events"][0]["types"] = ["sale"]
    assert check.problems(good) == []


def test_stop_date_must_be_the_first_closing_step(good):
    drum = good["ventures"][1]
    drum["events"].append(event("drum-e2", "2023-01-02", ["sale"]))
    assert check.problems(good) == []
    drum["stopped_on"] = "2023-01-02"
    fails(good, "drum", "not the first step, which was 2022-05-06")


def test_zero_is_not_a_way_to_say_unknown(good):
    first(good)["amount_m"] = 0
    fails(good, "amount_m")


def test_half_known_money(good):
    first(good)["usd_m"] = None
    fails(good, "all be given or all be empty")


def test_missing_amount_needs_at_least(good):
    good["ventures"][0]["total_is_minimum"] = False
    fails(good, "total_is_minimum must be true")


def test_check_does_not_change_the_data(good):
    before = deepcopy(good)
    check.problems(good)
    assert good == before


# One bad case for each remaining rule ---------------------------------------------------------------

@pytest.mark.parametrize("new, words", [
    (dict(group="gone"), "group 'gone' is not in the list"),
    (dict(founded=2019), "founding year has no source"),
    (dict(founded=2019, founded_sources=["nope"]), "'nope', which does not exist"),
    (dict(founded=2023, founded_sources=["s1"]), "founded after its first round"),
    (dict(city="Napier and Boston"), "more than one city"),
    (dict(status="Liquidated"), "does not fit its group"),
    (dict(stopped_on="2023-01-01"), "not in the stopped group"),
    (dict(name="Someone Else"), "not listed as supporting Someone Else"),
])
def test_bad_venture(good, new, words):
    good["ventures"][0].update(new)
    fails(good, "kite", words)


@pytest.mark.parametrize("new, words", [
    (dict(id="drum-r9"), "must look like kite-r1"),
    (dict(label="Series A bridge"), "can't be matched to a stage"),
    (dict(counts_in_total=False), "needs a note saying why"),
    (dict(lead_note="not as lead"), "lead_note but no lead"),
    (dict(valuation_currency_assumed=True), "no currency to assume"),
    (dict(valuation_m=5), "needs both an amount and a currency"),
    (dict(may_be_in_a_later_round=True, counts_in_total=False, note="Why."), "only makes sense for an amount"),
    (dict(date="2019-03-01"), "no NZD rate for 2019"),
    (dict(usd_basis="stated", usd_m=13), "far from the yearly rate"),
    (dict(currency="USD", usd_basis="stated"), "differs from the reported US dollar amount"),
])
def test_bad_round(good, new, words):
    first(good).update(new)
    fails(good, words)


def test_the_same_round_twice(good):
    rounds = good["ventures"][0]["rounds"]
    rounds.insert(1, {**rounds[0], "id": "kite-r3"})
    fails(good, "kite-r3", "listed twice")


@pytest.mark.parametrize("new, words", [
    (dict(id="s2"), "its id says s2"),
    (dict(published="soon"), "badly formed"),
    (dict(published="2024-01-02"), "published after it was retrieved"),
    (dict(retrieved="2024-01"), "not a full date"),
    (dict(retrieved="2024-01-02"), "retrieved after the facts-as-of date"),
])
def test_bad_source(good, new, words):
    good["sources"]["s1"].update(new)
    fails(good, "s1", words)


def test_stopped_before_its_first_round(good):
    good["ventures"][1]["stopped_on"] = good["ventures"][1]["events"][0]["date"] = "2019-01-01"
    fails(good, "drum", "stopped before its first round")


@pytest.mark.parametrize("raised, stopped", [("2022-05-06", "2022-05"), ("2022", "2022-03"), ("2022-05", "2022-05-02")])
def test_raising_and_stopping_in_the_same_month_or_year_is_possible(good, raised, stopped):
    drum = good["ventures"][1]
    kind = {4: "year", 7: "month", 10: "day"}
    drum["rounds"][0].update(date=raised, date_precision=kind[len(raised)])
    drum["events"][0].update(date=stopped, date_precision=kind[len(stopped)])
    drum["stopped_on"] = stopped
    assert check.problems(good) == []


def test_a_series_seed_is_a_seed(good):
    good["collection"]["groups"].append({"id": "seeded-2024-26", "name": "Seeds"})
    kite = good["ventures"][0]
    kite["group"] = "seeded-2024-26"
    kite["rounds"][1]["label"] = "Series Seed"
    assert check.problems(good) == []


def test_events_out_of_order(good):
    good["ventures"][1]["events"].append(event("drum-e2", "2021-01-01", ["funding"]))
    fails(good, "drum", "events are out of date order")


def test_missing_early_rounds_make_the_total_a_minimum(good):
    good["ventures"][1]["early_rounds_missing"] = True
    fails(good, "drum", "total_is_minimum must be true")


def test_the_facts_date_must_be_a_full_date(good):
    good["facts_as_of"] = "2024-01"
    fails(good, "full date")


def test_a_badly_formed_stop_date(good):
    good["ventures"][1]["stopped_on"] = "6 May 2022"
    fails(good, "drum", "stopped_on")


def test_a_closing_event_needs_a_source(good):
    good["ventures"][1]["events"][0]["sources"] = []
    fails(good, "drum", "events", "sources")


def test_a_minimum_valuation_needs_a_valuation(good):
    first(good)["valuation_is_minimum"] = True
    fails(good, "kite-r1", "there is no valuation")


@pytest.mark.parametrize("group, label, fits", [
    ("series-c-plus", "Series B", False), ("series-c-plus", "Series D", True), ("growing", "Series C", False),
    ("growing", "Seed", False), ("growing", "Series B extension", True), ("seeded-2024-26", "Series A", False),
    ("seeded-2024-26", "Pre-seed", True)])
def test_group_fits_the_rounds(good, group, label, fits):
    good["collection"]["groups"].append({"id": group, "name": "A group"})
    kite = good["ventures"][0]
    kite["group"] = group
    kite["rounds"][1]["label"] = label
    assert check.problems(good) == [] if fits else fails(good, "don't fit the group") is None


@pytest.mark.parametrize("break_it, words", [
    (lambda d: d["collection"].pop("groups"), "'groups' is a required property"),
    (lambda d: d["collection"].pop("caveats"), "'caveats' is a required property"),
    (lambda d: d["corrections"].pop("address"), "'address' is a required property"),
    (lambda d: d["currency_rates"]["NZD"].update({"2020": 0.65}), "currency_rates > NZD > 2020"),
    (lambda d: d["venture_firms"].append({"firm": "Kea Fund", "url": "", "read": True}), "'note' is a required property"),
    (lambda d: d.pop("investor_names"), "'investor_names' is a required property"),
    (lambda d: d["investor_names"].update({"Kea Ventures": ""}), "investor_names > Kea Ventures"),
])
def test_the_other_files_have_a_shape_too(good, break_it, words):
    break_it(good)
    fails(good, words)


def test_two_investors_cannot_share_a_link(good):
    first(good)["lead"], good["ventures"][1]["rounds"][0]["lead"] = "Kea Fund", "KEA fund"
    fails(good, "'KEA fund' and 'Kea Fund' would share the link 'kea-fund'")
    good["investor_names"] = {"KEA fund": "Kea Fund"}  # one investor after all
    assert check.problems(good) == []
    good["investor_names"] = {"KEA fund": "Kea Fund of Perth"}  # or two, told apart
    assert check.problems(good) == []


def test_a_doubtful_lead_has_no_page_so_it_shares_no_link(good):
    first(good).update(lead="Kea Fund", lead_note="not as lead")
    good["ventures"][1]["rounds"][0]["lead"] = "KEA fund"
    assert check.problems(good) == []


@pytest.mark.parametrize("lead", ["鸟", "Kea and "])
def test_an_investor_needs_a_link(good, lead):
    first(good)["lead"] = lead
    fails(good, "no letter from a to z or number")


def test_a_spelling_leads_straight_to_the_name_to_show(good):
    good["investor_names"] = {"Kea Ventures": "Kea Fund", "Kea Fund": "Kea"}
    fails(good, "'Kea Ventures' is shown as 'Kea Fund', which is itself listed as another spelling")


def test_undated_event_must_say_so(good):
    first(good, "events")["date_precision"] = "day"
    fails(good, "must be 'unknown'")


def test_collection_problems(good):
    good["collection"]["venture_order"].pop()
    fails(good, "venture_order")
    good["file_names"][0] = "other"
    fails(good, "its file is called other.json")
    good["industries"].append("Toys")
    fails(good, "listed twice")


# What the commands do with bad data -----------------------------------------------------------------

@pytest.fixture
def copy(tmp_path):
    for folder in ("data", "schema", "checks"):
        shutil.copytree(ROOT / folder, tmp_path / folder)
    return tmp_path


def halter(copy, old, new):
    path = copy / "data/ventures/halter.json"
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def test_good_facts_exit_with_0_and_write_the_site_file(copy, capsys):
    assert check.main(copy) == 0
    assert build.main(copy) == 0
    assert len(read_json(copy / build.OUTPUT)["ventures"]) == len(load()["ventures"])


def test_bad_facts_exit_with_1_and_write_nothing(copy, capsys):
    halter(copy, '"group": "series-c-plus"', '"group": "gone"')
    assert check.main(copy) == 1
    assert build.main(copy) == 1
    assert not (copy / build.OUTPUT).exists()
    assert "1 problem." in capsys.readouterr().out


def test_a_missing_field_is_a_sentence_not_a_crash(copy, capsys):
    halter(copy, '"rounds"', '"round"')
    assert check.main(copy) == 1
    assert "halter: 'rounds' is a required property" in capsys.readouterr().out


def test_a_missing_file_is_named(copy, capsys):
    (copy / "data/currency_rates.json").unlink()
    assert check.main(copy) == 1
    assert "currency_rates.json is missing" in capsys.readouterr().out


def test_a_missing_comma_names_the_file_and_line(copy, capsys):
    halter(copy, '"id": "halter",', '"id": "halter"')
    with pytest.raises(BadFile, match="halter.json, line 3"):
        load(copy)
    assert check.main(copy) == 1
    assert build.main(copy) == 1
    assert "halter.json, line 3" in capsys.readouterr().out


@pytest.mark.parametrize("address, fine", [(None, True), ("https://example.com/fix", True), ("mailto:fix@example.com", True),
                                           ("example.com", False), ("javascript:alert(1)", False)])
def test_corrections_address(copy, address, fine):
    write_json(copy / "data/corrections.json", {"about": "", "address": address})
    assert (check.everything(copy)[1] == []) is fine


# A report that prints only $ ------------------------------------------------------------------------

def bare_dollars(good):
    kite = good["ventures"][0]
    kite["rounds"][1].update(amount_m=5, currency="not stated")
    return kite


def test_an_amount_with_no_stated_currency_is_kept_and_never_converted(good):
    kite = bare_dollars(good)
    assert check.problems(good) == []
    kite["rounds"][1].update(usd_m=5, usd_basis="stated")
    fails(good, "kite-r2", "can't have a US dollar value")
    kite["rounds"][1].update(usd_m=None, usd_basis=None, amount_m=None)
    fails(good, "kite-r2", "needs an amount")


def test_an_amount_with_no_stated_currency_makes_the_total_a_minimum(good):
    bare_dollars(good)["total_is_minimum"] = False
    fails(good, "kite", "total_is_minimum must be true")


# Ventures looked at on a later day ------------------------------------------------------------------

def test_a_venture_added_later_has_its_own_facts_date(good):
    kite, drum = good["ventures"]
    kite["rounds"][1].update(date="2024-01-02", date_precision="day")
    fails(good, "kite-r2", "after the facts-as-of date")
    kite["facts_as_of"] = "2024-01-03"
    good["sources"]["s1"]["retrieved"] = "2024-01-03"
    assert check.problems(good) == []
    drum["rounds"].append(round_("drum-r2", "2024-01-02", "Series A", 1))
    fails(good, "drum-r2", "after the facts-as-of date")  # only the venture that was looked at later
    kite["facts_as_of"] = "2024-01"
    fails(good, "kite", "not a full date")


@pytest.mark.parametrize("label, date, fits", [("Seed", "2023-12-31", True), ("Seed", "2024-01-01", False),
                                              ("Pre-Series A", "2024-01-01", True), ("Series A", "2023-01-01", False)])
def test_a_venture_with_no_series_found(good, label, date, fits):
    good["collection"]["groups"].append({"id": "no-series-found", "name": "No Series A found"})
    kite = good["ventures"][0]
    kite["group"] = "no-series-found"
    kite["rounds"][1].update(label=label, date=date, date_precision="day")
    assert (check.problems(good) == []) is fits
