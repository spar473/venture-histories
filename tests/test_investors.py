"""Which investors led which rounds, on invented ventures."""
from histories.files import load
from histories.investors import investor_id, names_in
from histories.present import site
from tests.invented import dataset, round_, venture


def built(*ventures, **joined):
    data = dataset(*ventures)
    data["investor_names"] = joined.get("joined", {})
    return site(data)


def led(s):
    """Each investor's name with the rounds it led, in the order shown."""
    return [(i["name"], [r["round"] for r in i["rounds"]]) for i in s["investors"]]


def test_names_in_a_joint_lead():
    assert names_in("Kea Fund") == ["Kea Fund"]
    assert names_in("Kea Fund and Tui Capital") == ["Kea Fund", "Tui Capital"]
    assert names_in("Kea Fund, Tui Capital and Moa") == names_in("Kea Fund, Tui Capital, and Moa") == ["Kea Fund", "Tui Capital", "Moa"]
    assert names_in("Brand Fund 1 and Sandy Partners") == ["Brand Fund 1", "Sandy Partners"]


def test_links():
    assert [investor_id(n) for n in ("Matū Karihi", "10T Holdings", "Jubilee Glory (TPK)")] == \
           ["matu-karihi", "10t-holdings", "jubilee-glory-tpk"]


def test_a_joint_lead_counts_for_each_and_names_the_others():
    s = built(venture("kite", [round_("kite-r1", "2020-01-01", "Seed", 4, lead="Kea Fund, Tui Capital and Moa")]))
    assert [(i["name"], i["ventures"], [o["name"] for o in i["rounds"][0]["also"]]) for i in s["investors"]] == [
        ("Kea Fund", 1, ["Tui Capital", "Moa"]), ("Moa", 1, ["Kea Fund", "Tui Capital"]), ("Tui Capital", 1, ["Kea Fund", "Moa"])]
    assert s["investors"][0]["rounds"][0]["also"][0] == {"id": "tui-capital", "name": "Tui Capital"}


def test_two_spellings_are_one_investor_but_each_venture_keeps_its_own_words():
    s = built(venture("kite", [round_("kite-r1", "2021-01-01", "Seed", 4, lead="Kea Ventures and Moa")]),
              venture("reel", [round_("reel-r1", "2020-01-01", "Seed", 4, lead="Kea")]), joined={"Kea Ventures": "Kea"})
    assert led(s) == [("Kea", ["reel-r1", "kite-r1"]), ("Moa", ["kite-r1"])]
    assert s["investors"][1]["rounds"][0]["also"] == [{"id": "kea", "name": "Kea"}]
    assert "kea ventures" in s["investors"][0]["search"]  # the other spelling can still be searched for
    kite = s["ventures"][0]
    assert kite["leads"] == "Kea Ventures, Moa" and kite["rounds"][0]["lead"] == "Kea Ventures and Moa"
    assert kite["rounds"][0]["lead_parts"] == [
        {"text": "Kea Ventures", "investor": "kea"}, {"text": " and ", "investor": None}, {"text": "Moa", "investor": "moa"}]


def test_two_spellings_beside_one_round_count_it_once():
    s = built(venture("kite", [round_("kite-r1", "2020-01-01", "Seed", 4, lead="Kea and Kea Ventures")]), joined={"Kea Ventures": "Kea"})
    assert led(s) == [("Kea", ["kite-r1"])]
    assert s["investors"][0]["rounds"][0]["also"] == []


def test_a_doubtful_lead_and_an_unknown_one_are_left_out_and_counted():
    s = built(venture("kite", [round_("kite-r1", "2020-01-01", "Seed", 4, lead="Kea", lead_note="the only investor named"),
                               round_("kite-r2", "2021-01-01", "Series A", 4),
                               round_("kite-r3", "2022-01-01", "Series B", 4, lead="Moa")]))
    assert led(s) == [("Moa", ["kite-r3"])]
    assert s["who_led"] == "Reports say who led 1 of the 3 rounds here. No lead was found for 1, and the lead is in doubt for 1."
    assert [r["lead_parts"] for r in s["ventures"][0]["rounds"]] == [[], [], [{"text": "Moa", "investor": "moa"}]]
    assert s["ventures"][0]["rounds"][0]["lead"] == "Kea (the only investor named)"


def test_the_count_of_leads_leaves_out_what_there_is_none_of():
    known, missing = round_("kite-r1", "2020-01-01", "Seed", 4, lead="Kea"), round_("kite-r2", "2021-01-01", "Series A", 4)
    assert built(venture("kite", [known]))["who_led"] == "Reports say who led 1 of the 1 rounds here."
    assert built(venture("kite", [known, missing]))["who_led"].endswith("No lead was found for 1.")


def test_leading_twice_in_one_venture_is_one_venture_and_two_rounds():
    s = built(venture("kite", [round_("kite-r1", "2020-01-01", "Seed", 4, lead="Kea"), round_("kite-r2", "2021-01-01", "Series A", 4, lead="Kea")]))
    (kea,) = s["investors"]
    assert (kea["ventures"], kea["ventures_text"], kea["rounds_text"]) == (1, "1 venture", "2 rounds")


def test_order_is_by_ventures_then_rounds_then_name():
    s = built(venture("kite", [round_("kite-r1", "2020", "Seed", 4, lead="Zed, Älv and Bo"),  # 2020 alone is 1 July
                               round_("kite-r2", "2021-01-01", "Series A", 4, lead="Twice and Two"),
                               round_("kite-r3", "2022-01-01", "Series B", 4, lead="Thrice and Twice"),
                               round_("kite-r4", "2023-01-01", "Series C", 4, lead="Thrice"),
                               round_("kite-r5", "2023-06-01", "Series D", 4, lead="Thrice")]),
              venture("reel", [round_("reel-r1", "2020-06-30", "Seed", 4, lead="Zed"), round_("reel-r2", "2023-01-01", "Series A", 4, lead="Two")]))
    assert led(s) == [("Two", ["kite-r2", "reel-r2"]), ("Zed", ["reel-r1", "kite-r1"]),
                      ("Thrice", ["kite-r3", "kite-r4", "kite-r5"]), ("Twice", ["kite-r2", "kite-r3"]),
                      ("Älv", ["kite-r1"]), ("Bo", ["kite-r1"])]


def test_a_dots_note_says_the_amount_is_the_whole_round():
    bare = {**round_("kite-r3", "2022-01-01", "Series B", 2.7, "not stated", lead="Kea"), "usd_m": None, "usd_basis": None}
    s = built(venture("kite", [round_("kite-r1", "2020-01-01", "Seed", 10, "NZD", 6.5, "converted", lead="Kea"),
                               round_("kite-r2", "2021", "Series A", lead="Kea"), bare], total_is_minimum=True))
    assert [r["tip"] for r in s["investors"][0]["rounds"]] == [
        "Kite: Seed, 1 Jan 2020. Whole round: NZ$10m, about US$6.5m.",
        "Kite: Series A, 2021. Whole round: not disclosed.",
        "Kite: Series B, 1 Jan 2022. Whole round: $2.7m, currency not stated."]


def test_no_sum_of_money_is_ever_kept_for_an_investor():
    s = built(venture("kite", [round_("kite-r1", "2020-01-01", "Seed", 4, lead="Kea")]))
    assert set(s["investors"][0]) == {"id", "name", "ventures", "ventures_text", "rounds_text", "rounds", "search"}
    assert set(s["investors"][0]["rounds"][0]) == {"venture", "round", "also", "tip"}


def test_every_clear_lead_in_the_real_facts_reaches_its_investors():
    data = load()
    s = site(data)
    clear = [r for v in data["ventures"] for r in v["rounds"] if r["lead"] and not r.get("lead_note")]
    assert {r["round"] for i in s["investors"] for r in i["rounds"]} == {r["id"] for r in clear}
    assert len({i["id"] for i in s["investors"]}) == len(s["investors"])
    links = {p["investor"] for v in s["ventures"] for r in v["rounds"] for p in r["lead_parts"] if p["investor"]}
    assert links == {i["id"] for i in s["investors"]}


def test_every_joined_spelling_is_one_a_round_uses():
    data = load()
    stored = {n for v in data["ventures"] for r in v["rounds"] for n in names_in(r["lead"] or "")}
    assert set(data["investor_names"]) <= stored, "check the spelling in data/investor_names.json, or take the line out"
