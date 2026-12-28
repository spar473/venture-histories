"""The spot-check a person does before the site goes public.

    python -m histories.spot_check list                       what to check, with links
    python -m histories.spot_check list --all-rounds          every round, for when either ten go badly
    python -m histories.spot_check confirm halter-r2          the sources support it
    python -m histories.spot_check wrong halter-r2 "Why"      they don't, and why
    python -m histories.spot_check status                     what is left

Two things are checked: twenty rounds drawn at random, ten at a time, and every event that says a stopped venture closed,
went into receivership, administration or liquidation, or was sold. `confirm` is the only thing that sets
human_checked to true. It shows the fact and asks a person at the keyboard to type its id again, so a script
or an AI agent can't confirm something by accident. The one other way is decision 116 in docs/DECISIONS.md: the owner
confirms a closing in a message, and `record` writes it down with a note that says so.
"""
import argparse
import hashlib
import json
import random
import secrets
import sys
from datetime import date
from pathlib import Path

from . import tables
from .check import CLOSING_TYPES
from .dates import in_words
from .files import ROOT, BadFile, load, read_json, write_json

PICKS, PER_GROUP = 10, 2
# The first ten were drawn from the rounds on file on 23 December 2026, the second ten from every round added since.
PICK, SECOND = "checks/pick.json", "checks/pick-2.json"
RESULTS, CHECKLIST = "checks/results.json", "checks/checklist.md"
# The fingerprint of each draw. A different draw, or an edited one, fails the data check.
DRAWN = {PICK: "924eb3eaf50c1cbf", SECOND: "7cc095d4a92c6b8a"}


class Refused(Exception):
    """Something the person needs to read, not a crash."""


# The random tens ------------------------------------------------------------------------------------

def choose(eligible, seed):
    """Two rounds from each group, then two more from anywhere. The same seed always gives the same ten."""
    rng = random.Random(seed)
    first = [i for group in sorted(eligible) for i in rng.sample(eligible[group], PER_GROUP)]
    rest = [i for group in sorted(eligible) for i in eligible[group] if i not in first]
    return first + rng.sample(rest, PICKS - len(first))


def _once(path):
    if path.exists():
        raise Refused(f"Those ten rounds were already drawn on {read_json(path)['drawn_on']}, and can't be drawn again.")


def draw(data, root=ROOT, seed=None):
    path = Path(root) / PICK
    _once(path)
    eligible = {}
    for v in data["ventures"]:
        eligible.setdefault(v["group"], []).extend(r["id"] for r in v["rounds"])
    seed = seed or secrets.token_hex(8)
    write_json(path, {
        "about": "Drawn once. Two rounds from each group and two from anywhere. The seed and the list drawn from "
                 "are kept so anyone can repeat the draw and get the same ten.",
        "drawn_on": date.today().isoformat(), "seed": seed, "rounds": choose(eligible, seed), "drawn_from": eligible})


def added_since(first, data):
    """Every round that was not on file for the first draw, in the order the site lists them."""
    then = {i for ids in first["drawn_from"].values() for i in ids}
    return [r["id"] for v in data["ventures"] for r in v["rounds"] if r["id"] not in then]


def choose_second(added, seed):
    """Ten from the whole list, each as likely as the next. Some groups gained one round, so there is no share for each."""
    return random.Random(seed).sample(added, PICKS)


def draw_second(data, root=ROOT, seed=None):
    path = Path(root) / SECOND
    _once(path)
    first = read_json(Path(root) / PICK)
    added, seed = added_since(first, data), seed or secrets.token_hex(8)
    write_json(path, {
        "about": f"Drawn once, from every round added after the first draw on {first['drawn_on']}. The seed and the list "
                 "drawn from are kept so anyone can repeat the draw and get the same ten.",
        "drawn_on": date.today().isoformat(), "seed": seed, "rounds": choose_second(added, seed), "drawn_from": added})


def picks(root=ROOT):
    """Both draws, by file name. None for one that is missing."""
    return {name: read_json(Path(root) / name) if (Path(root) / name).exists() else None for name in DRAWN}


# What has been recorded -----------------------------------------------------------------------------

def facts_by_id(data):
    return {f["id"]: (v, f) for v in data["ventures"] for f in v["rounds"] + v["events"]}


def closing_events(data):
    return [e["id"] for v in data["ventures"] if v["group"] == "stopped"
            for e in v["events"] if CLOSING_TYPES & set(e["types"])]


def _hash(value):
    text = json.dumps(value, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def _status_shown(venture, sources):
    from .present import status_in_words  # the words the public reads, which can be milder than the stored ones
    return status_in_words(venture, sources)


def fingerprint(venture, fact, sources):
    """Changes whenever the fact, its sources or how the venture ended changes, so a confirmation can't outlive an edit."""
    seen = {k: x for k, x in fact.items() if k != "human_checked"}
    seen["sources"] = [[sources[i][k] for k in ("url", "publisher", "title")] for i in fact["sources"]]
    if CLOSING_TYPES & set(fact.get("types", [])):
        seen["ended"] = [venture["status"], _status_shown(venture, sources), venture["stopped_on"]]
    return _hash(seen)


def results(root=ROOT):
    path = Path(root) / RESULTS
    return read_json(path) if path.exists() else []


def record(data, fact_id, right, note=None, root=ROOT, on=None):
    known = facts_by_id(data)
    if fact_id not in known:
        raise Refused(f"There is no round or event called '{fact_id}'. Run 'list' to see the ids.")
    note = (note or "").strip() or None
    if not right and not note:
        raise Refused("Say what is wrong, so it can be fixed.")
    venture, fact = known[fact_id]
    fact["human_checked"] = right
    entry = {"fact": fact_id, "result": "confirmed" if right else "wrong", "on": on or date.today().isoformat(),
             "note": note, "fingerprint": fingerprint(venture, fact, data["sources"])}
    write_json(Path(root) / RESULTS, results(root) + [entry])
    write_json(Path(root) / f"data/ventures/{venture['id']}.json", venture)
    tables.write(data, Path(root))


def problems(data, log, drawn):
    """Part of the data check: every human_checked must agree with what a person recorded."""
    out, latest, known = [], {e["fact"]: e for e in log}, facts_by_id(data)
    for fact_id, (venture, fact) in known.items():
        entry = latest.get(fact_id)
        confirmed = bool(entry) and entry["result"] == "confirmed"
        if fact["human_checked"] and not confirmed:
            out.append(f"{fact_id}: human_checked is true, but no person's check is recorded for it")
        elif confirmed and not fact["human_checked"]:
            out.append(f"{fact_id}: a person confirmed it, but human_checked is false")
        elif confirmed and entry["fingerprint"] != fingerprint(venture, fact, data["sources"]):
            out.append(f"{fact_id}: changed since a person confirmed it on {entry['on']}. If only wording or a link "
                       "changed, confirm it again. If the fact was wrong, record a 'wrong' result first")
    # A fact marked wrong may have been taken out since. A confirmed one should still be there.
    out += [f"{RESULTS}: '{i}' is not a round or event" for i, entry in latest.items()
            if i not in known and entry["result"] == "confirmed"]
    for name, pick in drawn.items():
        if not pick:
            out += [f"{name}: is missing. Bring back the committed file. Don't draw again"] if DRAWN[name] else []
            continue
        if _hash(pick) != DRAWN[name]:
            out.append(f"{name}: the ten rounds are not the ones that were drawn")
        out += [f"{name}: '{i}' is no longer a round. If it never happened, record a 'wrong' result before taking it out"
                for i in pick["rounds"] if i not in known and latest.get(i, {}).get("result") != "wrong"]
    return out


# What the person sees -------------------------------------------------------------------------------

def _split(pick, data):
    """The drawn rounds still in the data, and those taken out because a person found they never happened."""
    known = facts_by_id(data)
    return [i for i in pick["rounds"] if i in known], [i for i in pick["rounds"] if i not in known]


def summary(data, log, drawn):
    """More than one wrong in either ten means every round is checked."""
    drawn = [p for p in drawn.values() if p]
    latest = {e["fact"]: e["result"] for e in log}
    ever_wrong = {e["fact"] for e in log if e["result"] == "wrong"}
    every_round = [r["id"] for v in data["ventures"] for r in v["rounds"]]
    wrong = [[i for i in p["rounds"] if i in ever_wrong] for p in drawn]
    everything = any(len(w) > 1 for w in wrong)
    must = (every_round if everything else [i for p in drawn for i in _split(p, data)[0]]) + closing_events(data)
    return {"wrong_picks": max(wrong, key=len, default=[]), "taken_out": [i for p in drawn for i in _split(p, data)[1]],
            "check_every_round": everything, "must": must,
            "left": [i for i in must if latest.get(i) != "confirmed"],
            "to_fix": [i for i in facts_by_id(data) if latest.get(i) == "wrong"]}  # whether or not it was drawn


def status_text(data, log, drawn):
    s = summary(data, log, drawn)
    lines = [f"{len(s['must']) - len(s['left'])} of {len(s['must'])} confirmed by a person."]
    if s["to_fix"]:
        lines.append("Marked wrong. Fix each one, then confirm it: " + ", ".join(s["to_fix"]))
    if s["taken_out"]:
        lines.append("Drawn, found wrong and taken out: " + ", ".join(s["taken_out"]))
    if s["check_every_round"]:
        lines.append(f"{len(s['wrong_picks'])} of the ten rounds in one draw were wrong, so every round needs checking. "
                     "Run: python -m histories.spot_check list --all-rounds")
    if None in drawn.values():
        lines.append("The second ten rounds have not been drawn yet.")
    lines.append(f"{len(s['left'])} left. The site stays private." if s["left"] else
                 "The site stays private until that is done." if s["to_fix"] or None in drawn.values() else "The spot-check is finished.")
    return "\n".join(lines)


def _describe(v, f, sources):
    """Everything a confirmation covers. A test fails if part of a fact is left out."""
    from .present import money  # the same wording as the site
    if "text" in f:
        lines = [f"Date: {f['date'] or 'not found'}", f"What happened: {f['text']}",
                 f"Kind: {', '.join(f['types']).replace('_', ' ')}"]
        if CLOSING_TYPES & set(f["types"]):
            lines.append(f"Status the site shows for {v['name']}: {_status_shown(v, sources)}. "
                         f"First step in closing: {v['stopped_on'] or 'none'}")
    else:
        lines = [f"Date: {f['date']}", f"Round: {f['label']}", f"Amount: {money(f['amount_m'], f['currency'])}",
                 f"Led by: {f['lead'] or 'not found'}" + (f" ({f['lead_note']})" if f.get("lead_note") else "")]
        if f["usd_m"] is not None and f["currency"] != "USD":
            lines.append(f"In US dollars: US${f['usd_m']}m, {f['usd_basis']}" +
                         (f" at {f['usd_rate']}, the latest rate of the {f['usd_rate_from']} by that day" if f.get("usd_rate") else
                          " at the average rate for the year" if f["usd_basis"] == "converted" else "") +
                         (", so no source will show it" if f["usd_basis"] == "converted" else ""))
        if f["valuation_m"]:
            lines.append(f"Valuation: {'above ' if f['valuation_is_minimum'] else ''}"
                         f"{money(f['valuation_m'], f['valuation_currency'])}"
                         f"{', currency assumed' if f.get('valuation_currency_assumed') else ''}")
        lines.append(f"Added to the total: {'yes' if f['counts_in_total'] else 'no'}" +
                     (", though it may be part of a later round" if f.get("may_be_in_a_later_round") else ""))
        if f["note"]:
            lines.append(f"Note: {f['note']}")
    for s in (sources[i] for i in f["sources"]):
        seen = "" if s["access"] == "page read" else f" ({s['access']})"
        lines.append(f"Source: {s['publisher']}, {s['title']}, {s['published'] or 'date not shown'}{seen}: {s['url']}")
    return lines


def checklist(data, log, drawn, all_rounds=False):
    known, latest = facts_by_id(data), {e["fact"]: e for e in log}
    groups = {g["id"]: g["name"] for g in data["collection"]["groups"]}
    drawn = [p for p in drawn.values() if p]
    gone = [i for p in drawn for i in _split(p, data)[1]]
    out = ["# Spot-check", "", "Open each link and see whether it supports what is written. Then run the command that fits.", ""]
    if gone:
        out += [f"Drawn, found wrong and taken out: {', '.join(gone)}. Each still counts as one of the wrong ones.", ""]
    parts = [("Every round", [r["id"] for v in data["ventures"] for r in v["rounds"]])] if all_rounds else [
        (f"Ten rounds, drawn on {in_words(p['drawn_on'])}", _split(p, data)[0]) for p in drawn]
    parts += [("How the ventures that closed, were sold or are in administration got there", closing_events(data))]
    for title, ids in parts:
        out += [f"## {title}", ""]
        for n, i in enumerate(ids, 1):
            v, f = known[i]
            done = latest.get(i)
            out.append(f"### {n}. {v['name']} ({groups[v['group']]})")
            out.append(f"Result: {done['result'] + ' on ' + done['on'] if done else 'not checked yet'}")
            out += [f"- {line}" for line in _describe(v, f, data["sources"])]
            out += ["", f"    python -m histories.spot_check confirm {i}",
                    f'    python -m histories.spot_check wrong {i} "what is wrong"', ""]
    return "\n".join(out)


def ask_a_person(question):
    if not sys.stdin.isatty():
        raise Refused("Only a person at a keyboard can record a check. Run this yourself in a terminal.")
    return input(question)


def _record_with_a_person(data, args, root, ask):
    known = facts_by_id(data)
    if args.fact in known:
        venture, fact = known[args.fact]
        print("\n".join([venture["name"], *_describe(venture, fact, data["sources"])]))
        said = ask(f"Type {args.fact} again if you opened the sources and they "
                   f"{'support all of this' if args.command == 'confirm' else 'do not support it'}: ")
        if said.strip() != args.fact:
            raise Refused("Nothing was recorded.")
    record(data, args.fact, args.command == "confirm", args.note, root)
    print(f"Recorded: {args.fact} {'confirmed' if args.command == 'confirm' else 'wrong'}.")


def main(argv=None, root=ROOT, ask=ask_a_person):
    parser = argparse.ArgumentParser(prog="python -m histories.spot_check")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("draw")
    commands.add_parser("draw-second")
    listing = commands.add_parser("list")
    listing.add_argument("--all-rounds", action="store_true")
    confirm = commands.add_parser("confirm")
    confirm.add_argument("fact")
    confirm.add_argument("note", nargs="?")
    wrong = commands.add_parser("wrong")
    wrong.add_argument("fact")
    wrong.add_argument("note")
    commands.add_parser("status")
    args = parser.parse_args(argv)
    root = Path(root)
    try:
        data = load(root)
        if args.command == "draw":
            draw(data, root)
            print("Drew ten rounds. Commit checks/pick.json so the draw is on record.")
            return 0
        if not (root / PICK).exists():
            raise Refused("The ten rounds have not been drawn yet. Run: python -m histories.spot_check draw")
        if args.command == "draw-second":
            draw_second(data, root)
            print(f"Drew ten more. Put {_hash(read_json(root / SECOND))} in DRAWN, and commit it with {SECOND}.")
            return 0
        drawn = picks(root)
        if args.command == "list":
            text = checklist(data, results(root), drawn, args.all_rounds)
            (root / CHECKLIST).write_text(text, encoding="utf-8", newline="\n")
            print(text)
            print(f"The same list, with links to click, is in {CHECKLIST}")
        elif args.command != "status":
            _record_with_a_person(data, args, root, ask)
        if args.command != "list":
            print(status_text(data, results(root), drawn))
        return 0
    except (Refused, BadFile) as problem:
        print(problem)
        return 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
