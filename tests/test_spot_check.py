"""The spot-check, always on a copy in a temporary folder. The real facts are never touched here."""
import io
import shutil

import pytest

from histories import check, ready, spot_check, tables
from histories.files import ROOT, load, read_json, write_json
from histories.present import site
from tests.test_reference import EXPECTED, NOTHING, differences_from_reference, first_given


def second_ten(data, first):
    """Ten of the original rounds, standing in for the second draw, whose own rounds came later."""
    others = [r["id"] for v in data["ventures"] for r in v["rounds"] if r["id"] not in first["rounds"]]
    return {"drawn_on": "2026-12-25", "seed": "1", "rounds": spot_check.choose_second(others, "1"), "drawn_from": others}


@pytest.fixture
def copy(tmp_path, monkeypatch):
    for folder in ("data", "schema", "checks"):
        shutil.copytree(ROOT / folder, tmp_path / folder)
    # Start from the original facts with nothing checked, whatever a person has corrected or recorded for real.
    data = first_given()
    for old in (tmp_path / "data/ventures").glob("*.json"):
        old.unlink()
    for v in data["ventures"]:
        for fact in v["rounds"] + v["events"]:
            fact["human_checked"] = False
        for r in v["rounds"]:  # these were converted at a yearly rate, before a known day needed its own
            if r["usd_basis"] == "converted" and r["date_precision"] == "day":
                r["usd_rate"] = data["currency_rates"][r["currency"]][r["date"][:4]]["rate"]
                r["usd_rate_from"] = "European Central Bank"
        write_json(tmp_path / f"data/ventures/{v['id']}.json", v)
    write_json(tmp_path / "data/sources.json", data["sources"])
    write_json(tmp_path / "data/currency_rates.json", data["currency_rates"])
    write_json(tmp_path / "data/facts_as_of.json", {"facts_as_of": data["facts_as_of"]})
    collection = {**data["collection"], "venture_order": [v["id"] for v in data["ventures"]]}
    write_json(tmp_path / "data/collection.json", collection)
    tables.write(data, tmp_path)
    (tmp_path / spot_check.RESULTS).unlink(missing_ok=True)
    second = second_ten(data, pick(tmp_path))
    write_json(tmp_path / spot_check.SECOND, second)
    monkeypatch.setitem(spot_check.DRAWN, spot_check.SECOND, spot_check._hash(second))
    return tmp_path


def run(copy, *args):
    """As if a person at the keyboard typed the id again when asked."""
    return spot_check.main(list(args), copy, ask=lambda question: args[1])


def found(copy):
    return check.everything(copy)[1]


def fact(copy, i):
    return spot_check.facts_by_id(load(copy))[i][1]


def pick(copy, name=spot_check.PICK):
    return read_json(copy / name)


def to_check(copy):
    """Both draws, then every closing or sale."""
    return pick(copy)["rounds"] + pick(copy, spot_check.SECOND)["rounds"] + spot_check.closing_events(load(copy))


def test_ten_rounds_with_at_least_two_from_each_group(copy):
    p, known = pick(copy), spot_check.facts_by_id(load(copy))
    groups = [known[i][0]["group"] for i in p["rounds"]]
    assert len(set(p["rounds"])) == 10
    assert set(groups) == {"series-c-plus", "growing", "seeded-2024-26", "stopped"}
    assert min(groups.count(g) for g in set(groups)) >= 2


def test_cannot_be_drawn_again(copy, capsys):
    before = pick(copy)
    assert run(copy, "draw") == 1
    assert "can't be drawn again" in capsys.readouterr().out
    assert pick(copy) == before


def test_a_swapped_pick_is_caught(copy):
    p = pick(copy)
    p["rounds"][0] = next(i for i in p["drawn_from"]["stopped"] if i not in p["rounds"])
    write_json(copy / spot_check.PICK, p)
    assert any("not the ones that were drawn" in x for x in found(copy))


def test_a_missing_pick_and_a_second_draw_are_caught(copy):
    (copy / spot_check.PICK).unlink()
    assert any("is missing" in x for x in found(copy))
    assert run(copy, "draw") == 0
    assert any("not the ones that were drawn" in x for x in found(copy))


def test_the_same_seed_gives_the_same_ten():
    p = read_json(ROOT / spot_check.PICK)
    assert spot_check.choose(p["drawn_from"], p["seed"]) == p["rounds"]


def test_every_stopped_venture_has_a_closing_event_to_check():
    data = first_given()
    ids = spot_check.closing_events(data)
    known = spot_check.facts_by_id(data)
    assert len(ids) == 15
    assert {known[i][0]["id"] for i in ids} == {v["id"] for v in data["ventures"] if v["group"] == "stopped"}


def test_confirming_sets_human_checked_and_keeps_everything_consistent(copy):
    assert run(copy, "confirm", "winely-e1") == 0
    assert fact(copy, "winely-e1")["human_checked"] is True
    assert fact(copy, "winely-r1")["human_checked"] is False
    assert found(copy) == []
    assert tables.out_of_date(load(copy), copy) == []


def test_wrong_needs_a_reason_and_leaves_the_fact_unchecked(copy):
    assert run(copy, "wrong", "winely-e1", "The notice says 18 November") == 0
    assert fact(copy, "winely-e1")["human_checked"] is False
    assert spot_check.results(copy)[-1]["note"] == "The notice says 18 November"
    with pytest.raises(spot_check.Refused):
        spot_check.record(load(copy), "winely-e1", False, "  ", copy)


def test_unknown_id_is_refused(copy, capsys):
    assert run(copy, "confirm", "nobody-r1") == 1
    assert "no round or event" in capsys.readouterr().out


def test_ticking_the_box_by_hand_is_caught(copy):
    v = read_json(copy / "data/ventures/winely.json")
    v["events"][0]["human_checked"] = True
    write_json(copy / "data/ventures/winely.json", v)
    assert any("no person's check is recorded" in x for x in found(copy))


def test_editing_a_confirmed_fact_is_caught(copy):
    run(copy, "confirm", "winely-e1")
    v = read_json(copy / "data/ventures/winely.json")
    v["events"][0]["text"] = "Something else."
    write_json(copy / "data/ventures/winely.json", v)
    assert any("changed since a person confirmed it" in x for x in found(copy))
    run(copy, "confirm", "winely-e1")
    assert found(copy) == []


def test_changing_a_source_or_the_status_after_a_check_is_caught(copy):
    run(copy, "confirm", "winely-e1")
    sources = read_json(copy / "data/sources.json")
    write_json(copy / "data/sources.json", {**sources, "wine-g": {**sources["wine-g"], "url": "https://example.com/"}})
    assert any("changed since a person confirmed it" in x for x in found(copy))
    write_json(copy / "data/sources.json", sources)
    assert found(copy) == []
    v = read_json(copy / "data/ventures/winely.json")
    write_json(copy / "data/ventures/winely.json", {**v, "status": "Closed"})
    assert any("changed since a person confirmed it" in x for x in found(copy))


def test_only_a_person_at_a_keyboard_can_record_a_check(copy, capsys, monkeypatch):
    monkeypatch.setattr("sys.stdin", io.StringIO("winely-e1\n"))  # what a script would do
    assert spot_check.main(["confirm", "winely-e1"], copy) == 1
    assert "Only a person" in capsys.readouterr().out
    assert spot_check.main(["confirm", "winely-e1"], copy, ask=lambda q: "yes") == 1  # not the id
    assert fact(copy, "winely-e1")["human_checked"] is False
    assert spot_check.results(copy) == []


def test_the_person_is_shown_everything_a_confirmation_covers():
    """Changing any part of a fact must change what the person reads."""
    data = first_given()
    known = spot_check.facts_by_id(data)
    new = {"date": "1999", "types": ["sale"], "sources": ["wine-g"], "currency": "AUD", "valuation_currency": "AUD",
           "usd_basis": "other"}
    hidden = {"id", "human_checked", "date_precision"}  # the id is asked for; precision follows from the date
    for i in ("halter-r7", "neara-r1", "tracksuit-r3", "ubco-r4", "winely-e1"):
        venture, fact_ = known[i]
        before = spot_check._describe(venture, fact_, data["sources"])
        for key, value in fact_.items():
            if key in hidden or (value is None and key != "note"):
                continue
            if key == "valuation_is_minimum" and fact_["valuation_m"] is None:
                continue  # says nothing without a valuation
            if key in ("usd_m", "usd_basis") and fact_["currency"] == "USD":
                continue  # the data check makes these repeat the amount
            other = new.get(key) or (not value if isinstance(value, bool) else value * 2 if isinstance(value, (int, float))
                                     else "Something else")
            if other != value:
                assert spot_check._describe(venture, {**fact_, key: other}, data["sources"]) != before, (i, key)


def test_ready_to_publish_only_when_all_is_done(copy, capsys):
    write_json(copy / "data/corrections.json", {"about": "", "address": None})
    assert ready.main(copy) == 1
    said = capsys.readouterr().out
    assert f"{len(to_check(copy))} facts still need a person's check" in said and "no address for corrections" in said
    for i in to_check(copy):
        run(copy, "confirm", i)
    assert [x for x in ready.reasons(copy)] == ["There is no address for corrections. Put one in data/corrections.json"]
    write_json(copy / "data/corrections.json", {"about": "", "address": "https://example.com/fix"})
    assert ready.main(copy) == 0


def test_a_fact_marked_wrong_blocks_publishing_even_if_it_was_not_drawn(copy, capsys):
    write_json(copy / "data/corrections.json", {"about": "", "address": "https://example.com/fix"})
    for i in to_check(copy):
        run(copy, "confirm", i)
    assert ready.main(copy) == 0
    for i in ("halter-r1", "heidi-e1"):  # neither is on the list
        run(copy, "wrong", i, "The story says something else")
    capsys.readouterr()
    assert ready.main(copy) == 1
    assert "marked these wrong, and nobody has confirmed a fix: halter-r1, heidi-e1" in capsys.readouterr().out
    run(copy, "status")
    said = capsys.readouterr().out
    assert "halter-r1, heidi-e1" in said and "finished" not in said
    run(copy, "confirm", "halter-r1")
    run(copy, "confirm", "heidi-e1")
    assert ready.main(copy) == 0


def test_a_wrong_fact_can_be_taken_out(copy):
    run(copy, "wrong", "heidi-e1", "The story is about another company")
    v = read_json(copy / "data/ventures/heidi.json")
    write_json(copy / "data/ventures/heidi.json", {**v, "events": [e for e in v["events"] if e["id"] != "heidi-e1"]})
    assert found(copy) == []


def test_a_drawn_round_that_never_happened_can_be_taken_out(copy, capsys):
    p, known = pick(copy), spot_check.facts_by_id(load(copy))
    gone = next(i for i in p["rounds"] if len(known[i][0]["rounds"]) > 1 and known[i][1] != known[i][0]["rounds"][0])

    def take_out():
        path = copy / f"data/ventures/{known[gone][0]['id']}.json"
        v = read_json(path)
        write_json(path, {**v, "rounds": [r for r in v["rounds"] if r["id"] != gone]})
    before = (copy / f"data/ventures/{known[gone][0]['id']}.json").read_text(encoding="utf-8")
    take_out()
    assert any(f"'{gone}' is no longer a round" in x for x in found(copy))  # not without saying why
    (copy / f"data/ventures/{known[gone][0]['id']}.json").write_text(before, encoding="utf-8")
    run(copy, "wrong", gone, "The story is about another company")
    take_out()
    assert spot_check.problems(load(copy), spot_check.results(copy), spot_check.picks(copy)) == []
    assert run(copy, "list") == 0
    assert f"found wrong and taken out: {gone}" in capsys.readouterr().out
    left = [i for i in to_check(copy) if i != gone]
    for i in left:
        run(copy, "confirm", i)
    state = spot_check.summary(load(copy), spot_check.results(copy), spot_check.picks(copy))
    assert state["must"] == left and state["left"] == [] and state["wrong_picks"] == [gone]  # it still counts as wrong
    said = spot_check.status_text(load(copy), spot_check.results(copy), spot_check.picks(copy))
    assert "The spot-check is finished." in said and f"taken out: {gone}" in said


def test_a_confirmed_fact_can_not_quietly_vanish_or_lose_its_tick(copy):
    run(copy, "confirm", "heidi-e1")
    path = copy / "data/ventures/heidi.json"
    v = read_json(path)
    write_json(path, {**v, "events": [{**e, "human_checked": False} for e in v["events"]]})
    assert any("human_checked is false" in x for x in found(copy))
    write_json(path, {**v, "events": [e for e in v["events"] if e["id"] != "heidi-e1"]})
    assert any("'heidi-e1' is not a round or event" in x for x in found(copy))


@pytest.mark.parametrize("part", ["title", "publisher"])
def test_a_confirmation_covers_what_the_source_is_called(copy, part):
    run(copy, "confirm", "winely-e1")
    sources = read_json(copy / "data/sources.json")
    sources["wine-g"][part] = "Something else"
    write_json(copy / "data/sources.json", sources)
    assert any("changed since a person confirmed it" in x for x in found(copy))


def test_new_wording_only_needs_confirming_again(copy):
    """It must not count as an error in the research, which could mean checking all 110 rounds."""
    data = load(copy)
    known = spot_check.facts_by_id(data)
    two = pick(copy)["rounds"][:2]
    for i in two:
        run(copy, "confirm", i)
        path = copy / f"data/ventures/{known[i][0]['id']}.json"
        v = read_json(path)
        next(r for r in v["rounds"] if r["id"] == i)["note"] = "Clearer words."
        write_json(path, v)
    assert all("confirm it again" in x for x in found(copy)) and len(found(copy)) == 2
    for i in two:
        run(copy, "confirm", i)
    assert found(copy) == []
    assert spot_check.summary(load(copy), spot_check.results(copy), spot_check.picks(copy))["check_every_round"] is False


def test_the_person_is_asked_about_the_words_the_public_reads():
    data = load()
    known = spot_check.facts_by_id(data)
    shown = {v["id"]: v["status"] for v in site(data)["ventures"]}
    for i in spot_check.closing_events(data):
        venture, fact_ = known[i]
        lines = "\n".join(spot_check._describe(venture, fact_, data["sources"]))
        assert f"Status the site shows for {venture['name']}: {shown[venture['id']]}." in lines
        assert ": Liquidated" not in lines and "Wound down" not in lines


def test_the_first_confirmation_breaks_no_other_check(copy):
    """The reference comparison and the site's data must both survive a person doing their job."""
    run(copy, "confirm", "halter-r2")
    assert found(copy) == []
    data = load(copy)
    assert differences_from_reference(data, **NOTHING) == EXPECTED  # the copy already has every change undone
    facts = sum(len(v["rounds"]) + len(v["events"]) for v in data["ventures"])
    assert sum(f["checked"] for v in site(data)["ventures"] for f in v["rounds"] + v["events"]) == 1
    assert f"All {facts} rounds" in site(data)["sourced"]


def test_one_wrong_round_is_allowed_but_two_mean_checking_every_round(copy):
    data, p = load(copy), pick(copy)
    state = lambda: spot_check.summary(data, spot_check.results(copy), spot_check.picks(copy))  # noqa: E731
    closings, rounds = len(spot_check.closing_events(data)), sum(len(v["rounds"]) for v in data["ventures"])
    assert len(state()["must"]) == 20 + closings
    run(copy, "wrong", p["rounds"][0], "Wrong amount")
    assert state()["check_every_round"] is False
    run(copy, "wrong", p["rounds"][1], "Wrong date")
    assert state()["check_every_round"] is True
    assert len(state()["must"]) == rounds + closings
    run(copy, "confirm", p["rounds"][0])  # fixing it later does not undo that it was wrong
    assert state()["check_every_round"] is True


def test_finished_only_when_all_are_confirmed(copy, capsys):
    data = load(copy)
    for i in to_check(copy):
        assert "finished" not in spot_check.status_text(data, spot_check.results(copy), spot_check.picks(copy))
        run(copy, "confirm", i)
    assert "The spot-check is finished." in spot_check.status_text(load(copy), spot_check.results(copy), spot_check.picks(copy))


def test_the_list_shows_links_and_commands(copy, capsys):
    run(copy, "list")
    text = capsys.readouterr().out
    assert "https://gazette.govt.nz/notice/id/2025-al6621" in text
    assert "python -m histories.spot_check confirm winely-e1" in text


def test_the_second_ten_come_only_from_rounds_added_after_the_first_draw(tmp_path):
    data, first = load(), read_json(ROOT / spot_check.PICK)
    write_json(tmp_path / spot_check.PICK, first)
    spot_check.draw_second(data, tmp_path, "any seed")
    second = pick(tmp_path, spot_check.SECOND)
    before = {i for ids in first["drawn_from"].values() for i in ids}
    assert len(set(second["rounds"])) == 10 and not before & set(second["drawn_from"])
    assert before | set(second["drawn_from"]) >= {r["id"] for v in data["ventures"] for r in v["rounds"]}
    assert spot_check.choose_second(second["drawn_from"], second["seed"]) == second["rounds"]
    with pytest.raises(spot_check.Refused, match="can't be drawn again"):
        spot_check.draw_second(data, tmp_path)


def test_an_edited_or_missing_second_draw_is_caught(copy):
    second = pick(copy, spot_check.SECOND)
    write_json(copy / spot_check.SECOND, {**second, "rounds": second["rounds"][::-1]})
    assert any(x.startswith(spot_check.SECOND) and "not the ones that were drawn" in x for x in found(copy))
    (copy / spot_check.SECOND).unlink()
    assert any(x.startswith(spot_check.SECOND) and "is missing" in x for x in found(copy))


def test_publishing_needs_both_draws(copy, monkeypatch, capsys):
    write_json(copy / "data/corrections.json", {"about": "", "address": "https://example.com/fix"})
    for i in to_check(copy):
        run(copy, "confirm", i)
    assert ready.main(copy) == 0
    (copy / spot_check.SECOND).unlink()
    monkeypatch.setitem(spot_check.DRAWN, spot_check.SECOND, None)
    assert ready.reasons(copy) == [f"{spot_check.SECOND} has not been drawn yet"]
    capsys.readouterr()
    run(copy, "status")
    said = capsys.readouterr().out
    assert "have not been drawn yet" in said and "finished" not in said


def test_two_wrong_in_the_second_ten_means_checking_every_round(copy):
    data, second = load(copy), pick(copy, spot_check.SECOND)["rounds"]
    log = [{"fact": i, "result": "wrong"} for i in (second[0], pick(copy)["rounds"][0])]
    assert not spot_check.summary(data, log, spot_check.picks(copy))["check_every_round"]  # one in each ten
    log.append({"fact": second[1], "result": "wrong"})
    state = spot_check.summary(data, log, spot_check.picks(copy))
    assert state["check_every_round"] and state["wrong_picks"] == second[:2]
    assert {r["id"] for v in data["ventures"] for r in v["rounds"]} <= set(state["must"])
