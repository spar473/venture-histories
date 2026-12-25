"""Whether the site may be made public. Run: python -m histories.ready

Exits with 1 until everything is done, so any step that publishes the site must run this first.
"""
import sys

from . import check, spot_check
from .files import ROOT, BadFile


def reasons(root=ROOT):
    """Everything that still stands in the way, in plain sentences."""
    try:
        data, found = check.everything(root)
    except BadFile as slip:
        return [str(slip)]
    if found:
        return ["The data check fails. Run: python -m histories.check"]
    out = []
    drawn = spot_check.picks(root)
    out += [f"{name} has not been drawn yet" for name, pick in drawn.items() if not pick]
    state = spot_check.summary(data, spot_check.results(root), drawn)
    left = state["left"]
    if left:
        out.append(f"{len(left)} facts still need a person's check. Run: python -m histories.spot_check status")
    if state["to_fix"]:
        out.append("A person marked these wrong, and nobody has confirmed a fix: " + ", ".join(state["to_fix"]))
    if not data["corrections"]["address"]:
        out.append("There is no address for corrections. Put one in data/corrections.json")
    return out


def main(root=ROOT):
    found = reasons(root)
    print("\n".join(["Not ready to publish.", *("- " + x for x in found)]) if found else "Ready to publish.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
