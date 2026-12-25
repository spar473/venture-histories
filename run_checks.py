"""Runs everything a pull request must pass, in order, and stops at the first failure.

    python run_checks.py
"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NPM = shutil.which("npm") or "npm"
STEPS = [
    ("Data check", [sys.executable, "-m", "histories.check"], ROOT),
    ("Python tests", [sys.executable, "-m", "pytest", "-q"], ROOT),
    ("Make the site's data", [sys.executable, "-m", "histories.build"], ROOT),
    ("Type check", [NPM, "run", "--silent", "typecheck"], ROOT / "site"),
    ("Site tests", [NPM, "run", "--silent", "test"], ROOT / "site"),
    ("Build", [NPM, "run", "--silent", "build"], ROOT / "site"),
]


def main():
    for name, command, folder in STEPS:
        print(f"\n== {name}", flush=True)
        if subprocess.run(command, cwd=folder).returncode:
            print(f"\nFAILED: {name}")
            return 1
    print("\nPASSED: " + ", ".join(name for name, *_ in STEPS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
