# Venture Histories

How 51 real New Zealand and Australian startups raised their money, on one timeline, with a link to the report behind every round. Some are still growing, some raised once and carried on, and some closed or were sold.

**[Open the site](https://spar473.github.io/venture-histories/)**

![The front page: each startup is a line, and each round is a dot on it](docs/screens/all-ventures.png)

You can open any startup to see its rounds, compare two or three side by side, or type a deal of your own and see how big the company would have to become for it to pay off.

## What it can't tell you

- **Who will succeed.** It gives no odds, scores or advice on any company. It only shows what was reported.
- **How startups usually do.** The list was picked by hand, so it can't show success rates or compare the two countries.
- **Everything that happened.** Many rounds are never announced. A gap means nothing was found, not that nothing happened.
- **That every report is right.** Reports can be wrong or out of date, and some disagree. Each round and event links to its sources, so you can read them yourself.

## Report a mistake

[Open an issue](https://github.com/spar473/venture-histories/issues) with the startup's name, what is wrong, and a link to a public page that shows it. If you work at the company, please still send a link, so readers can check it too.

## Run it yourself

You need Python 3.12 or later and Node 26 (22.22.2 and 24.15 or later also work).

```powershell
pip install -r requirements.txt
npm ci --prefix site
npm run dev --prefix site
```

Then open the address it prints. To run every check:

```powershell
python run_checks.py
```

## How it works

The facts are plain files in `data/`, one for each startup. Python checks them, works out every number and writes the words. The site only draws the result, apart from the Payoff page, which does its sums on what you type.

| Path | What it is |
|---|---|
| `data/` | The facts and their sources, and a spreadsheet copy in `data/tables/` |
| `histories/` | Python: the checks, the calculations and the wording |
| `site/` | The site: React, TypeScript and Vite |
| `tests/` | The Python tests, and every correction made so far |
| `docs/` | [How each number is worked out](docs/LEARN.md), [why it was built this way](docs/DECISIONS.md) and [how the facts are kept up to date](docs/UPDATING.md) |

## Reusing it

- **The code** is under the [MIT License](LICENSE).
- **The facts and wording** (`data/`, `docs/` and the words on the site) are under [CC BY 4.0](LICENSE-DATA). You can reuse them if you credit Venture Histories, link to it and say what you changed.

The reports it links to belong to their publishers. The site's typeface, [Inter](https://github.com/rsms/inter), is under the SIL Open Font License.
