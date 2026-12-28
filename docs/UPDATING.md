# Keeping the facts up to date

Most changes from here are new facts, and corrections to old ones. The owner decides on any new feature, and [DECISIONS.md](DECISIONS.md) records it.

## When

- **Every three months:** look for news of every startup on the site.
- **When someone reports a mistake:** read the page they link to. Fix it only if the page says so.

## The three-monthly check

1. Search for each startup by name. Look for new rounds, valuations, closings and sales.
2. Open every report you use. A headline or a search result is not enough.
3. Add each new fact, or correct an old one, as described below.
4. Put the date you finished in `data/facts_as_of.json`, even if you found nothing. That date shows on every page. Then take `facts_as_of` out of any startup's own file, because one date now covers them all.
5. Run `python run_checks.py`.

If you only looked at some of the startups, leave `data/facts_as_of.json` alone. Put the new date in `facts_as_of` in the files of the ones you looked at. For a startup in the original list, that also needs a `corrected` line in `tests/reference/changes.json`, with `null` as its old value.

## Rules for a fact

- It needs a public page that you opened and that says it.
- What isn't known stays unknown. Never use zero, and never guess.
- If a report prints only `$`, use the currency `not stated`. The amount is shown, but not converted or added to a total.
- A raise that is still open is an event, not a round, until a report says money came in.
- If a report gives everything raised so far, that is not a round.
- If two reports disagree, say so under `conflicts`.

## Change or add a fact

1. **If a person had confirmed the fact and it turned out wrong, record that first:** `python -m histories.spot_check wrong halter-r2 "why"`. If you only want clearer wording or a new link, skip this.
2. **Edit the startup's file** in `data/ventures/`. A new source goes in `data/sources.json`.
3. **List the change, with its reason,** in `tests/reference/changes.json`. A corrected amount, date or label goes in `corrected`. The id of a new round, event, startup or source goes in `added`. If an old round uses a new source, its `sources` line also goes in `corrected`. Something you removed goes in `TAKEN_OUT` in `tests/test_reference.py`.
4. **Run** `python -m histories.tables`, which updates the spreadsheet copies.
5. **Run** `python run_checks.py`. A few site tests hold real figures on purpose. If you changed one, the failing test shows the old and new text. Check the new one against the source, then update the test.
6. **Have a person compare the new fact with its source,** then run `python -m histories.spot_check confirm halter-r2`. It asks them to type the id again, so a script can't do it by accident. Decision 116 in [DECISIONS.md](DECISIONS.md) gives the one other way.

### What the filters use

- **Area:** each industry in `data/industries.json` must be in exactly one area in `data/areas.json`.
- **AI:** put the id of a source that says the product uses AI in `ai_source`.
- **Overseas:** put where it moved, or is also based, in `overseas`, with the id of the source that says so.
- **Stage, and going or closed:** worked out from the rounds and the closing date.

### Investors

The Investors tab is made from each round's `lead`, so a new round appears there without extra work. Write a joint lead as "Kea Fund, Tui Capital and Moa". If a report leaves doubt about who led, say why in `lead_note`. That round then stays out of the tab.

If reports spell one investor in two ways, add a line to `data/investor_names.json`, with the other spelling first and the name to show second:

```json
"AirTree Ventures": "Airtree"
```

Leave the round's `lead` as it is. Its venture's page keeps those words. Join two names only if you are sure they are one investor. If the data check says two investors would share a link, join them here, or give one a clearer name here.

### Amounts in other currencies

If a report gives the amount in US dollars, use that, with `"usd_basis": "stated"`. If not, multiply by a central bank's rate for that day. Put the rate in `usd_rate` and the bank in `usd_rate_from`. If the day isn't known, use the year's average from `data/currency_rates.json` and leave those two out.

The check compares amounts in NZ$, A$ and £ with that year's average rate, so it notices an extra zero. It can't do that for US$, so look at those twice.

## The check before publishing

Twenty rounds were drawn at random, ten at a time, and saved in `checks/`. A person compares those, and every closing or sale, with their sources.

| Command | What it does |
|---|---|
| `python -m histories.spot_check list` | Shows what to check, with links. Also writes `checks/checklist.md`. |
| `python -m histories.spot_check confirm halter-r2` | Records that the sources support it. |
| `python -m histories.spot_check wrong halter-r2 "why"` | Records what is wrong. |
| `python -m histories.spot_check status` | Shows what is left. |

If more than one round in either ten is wrong, every round needs checking. Finish any changes to wording first, because editing a fact cancels its confirmation.

`python -m histories.ready` fails until all of that is done. Any step that publishes the site must run it first.
