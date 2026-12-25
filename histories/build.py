"""Checks the facts, then writes the one file the site reads, and the cases its Payoff tests use.

Run: python -m histories.build
"""
import json
import sys

from . import check, payoff
from .files import ROOT, BadFile, write_json
from .present import site

OUTPUT = "site/src/generated/site.json"
CASES = "site/src/generated/payoff-cases.json"  # only the site's tests read it


def write_cases(root=ROOT):
    write_json(root / CASES, payoff.cases())


def main(root=ROOT):
    try:
        data, found = check.everything(root)
    except BadFile as slip:
        found = [str(slip)]
    if found:
        print("\n".join("PROBLEM " + line for line in found))
        print("Nothing was built. Fix the facts first.")
        return 1
    path = root / OUTPUT
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(site(data), ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    write_cases(root)
    print(f"Wrote {OUTPUT}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
