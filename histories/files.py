"""Reads and writes the data files. Always UTF-8, so names such as Matū survive on Windows."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class BadFile(Exception):
    """A data file that is missing, or can't be read as JSON, usually because of a missing comma or quote."""


def read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise BadFile(f"{Path(path).name} is missing.") from None
    except json.JSONDecodeError as error:
        raise BadFile(f"{Path(path).name}, line {error.lineno}: {error.msg}. Often the slip is on the line above.") from None


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(value, ensure_ascii=False, indent=2) + "\n"
    path.write_text(text, encoding="utf-8", newline="\n")


def load(root=ROOT):
    """Everything in data/, with ventures in the order the site lists them."""
    data = Path(root) / "data"
    collection = read_json(data / "collection.json")
    found = {}
    for path in sorted((data / "ventures").glob("*.json")):
        found[path.stem] = read_json(path)
    order = collection.get("venture_order", [])  # the data check says so if it is missing
    names = [i for i in order if i in found] + [i for i in found if i not in order]
    return {
        "facts_as_of": read_json(data / "facts_as_of.json").get("facts_as_of"),
        "collection": collection,
        "ventures": [found[i] for i in names],
        "file_names": names,
        "sources": read_json(data / "sources.json"),
        "currency_rates": read_json(data / "currency_rates.json"),
        "industries": read_json(data / "industries.json"),
        "areas": read_json(data / "areas.json"),
        "venture_firms": read_json(data / "venture_firms.json"),
        "investor_names": read_json(data / "investor_names.json"),
        "corrections": read_json(data / "corrections.json"),
    }
