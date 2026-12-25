"""The sums on the Payoff page. The expected answers were worked out by hand from the owner's formulas."""
import json

import pytest

from histories import build
from histories.payoff import cases, deal, in_millions, in_months, in_percent, runway

EXAMPLE = dict(cheque=0.25, valuation=10, rounds=3, given_up=20, wanted=10)


def test_the_owners_worked_example():
    a = deal(**EXAMPLE)
    assert a["start"] == pytest.approx(0.025)             # 0.25 / 10
    assert a["end"] == pytest.approx(0.0128)              # 2.5% x 0.8 x 0.8 x 0.8
    assert a["sale"] == pytest.approx(195.3125)           # 10 x 10 / 0.512
    assert a["money_back"] == pytest.approx(19.53125)     # 10 / 0.512
    assert [in_percent(a["start"]), in_percent(a["end"]), in_millions(a["sale"]), in_millions(a["money_back"])] == \
        ["2.5%", "1.28%", "US$195.3m", "US$19.5m"]


def test_the_cheque_gets_back_what_was_wanted():
    """The share left at the end of the sale it asks for is worth the return asked for."""
    for change in ({}, dict(rounds=7), dict(given_up=33), dict(cheque=2), dict(wanted=2.5)):
        typed = {**EXAMPLE, **change}
        a = deal(**typed)
        assert a["end"] * a["sale"] == pytest.approx(typed["cheque"] * typed["wanted"])
        assert a["end"] * a["money_back"] == pytest.approx(typed["cheque"])


@pytest.mark.parametrize("change, problem", [
    (dict(cheque=None), "no_cheque"), (dict(cheque=0), "cheque_zero"), (dict(cheque=11), "cheque_over_valuation"),
    (dict(valuation=0), "valuation_zero"), (dict(rounds=1.5), "rounds_not_whole"), (dict(rounds=21), "too_many_rounds"),
    (dict(given_up=100), "all_given_up"), (dict(given_up=120), "given_up_not_a_share"), (dict(wanted=0), "wanted_zero"),
    (dict(given_up=99.9, rounds=4), "too_big")])
def test_numbers_that_can_not_work(change, problem):
    assert deal(**{**EXAMPLE, **change}) == {"problem": problem}


def test_how_long_the_money_lasts():
    assert runway(2, 80) == {"months": 25}  # 2,000 thousand / 80 thousand
    assert runway(2, 0) == {"problem": "spending_zero"}
    assert runway(None, 80) == {"problem": "no_raised"}
    assert runway(200, 100) == {"problem": "lasts_too_long"}


@pytest.mark.parametrize("n, words", [(0.04, "under US$0.1m"), (0.05, "US$0.1m"), (999.94, "US$999.9m"), (999.96, "US$1b"),
                                      (1250, "US$1.3b"), (999_960, "US$1t"), (1_500_000, "US$1.5t")])
def test_money_in_words(n, words):
    assert in_millions(n) == words


def test_months_in_words():
    assert [in_months(n) for n in (0.5, 1, 1.04, 9.94, 25, 24.5)] == ["under 1 month", "1 month", "1 month", "9.9 months", "25 months", "25 months"]


def test_the_cases_cover_every_problem_and_reach_the_site(tmp_path):
    import inspect
    import re

    from histories import payoff
    named = set(re.findall(r'"problem": f?"(\w+)"', inspect.getsource(payoff)))
    named |= {"no_cheque", "no_valuation", "cheque_zero", "valuation_zero"}  # built from the name of the box
    named -= {"no_", ""}
    c = cases()
    assert {x["answer"]["problem"] for part in c.values() for x in part if "problem" in x["answer"]} == named
    build.write_cases(tmp_path)
    assert json.loads((tmp_path / build.CASES).read_text(encoding="utf-8")) == c
