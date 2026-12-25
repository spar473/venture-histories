# Reviews

**The five reviewers are AI roles, not real executives.** Each was a separate AI agent told to write as a senior person in that job. No venture capital partner, data officer, designer, engineer or lawyer has looked at this site. Nothing here is legal advice.

| Role | Asked |
|---|---|
| Venture capital partner (VC) | Is it useful, fair and quick to read? |
| Chief data officer (DATA) | Are the maths, sources and gaps right and honest? |
| Chief design officer (DES) | Layout, reading ease, phones, accessibility |
| Chief technology officer (TECH) | Code, tests, structure, upkeep |
| General counsel (LAW) | Could any wording be unfair to a named company, or break the project's rules? |

**How a round worked.** The built site was photographed at 360 px and 1200 px, in light and dark: All ventures, One venture (Halter, Winely, Opum, Ubco, Heidi), Compare (two and three ventures) and Sources. Each reviewer worked alone first and gave evidence, a severity and a fix. Then each read the other four reviews and said what they agreed with, disputed or had missed. The builder settled disputes and made the fixes.

**What reviewers couldn't change:** the facts, the rules for working out numbers, and the rule against odds and verdicts. Ideas about those are in [Ideas for the owner](#ideas-for-the-owner).

**Result.** Three rounds were run, which was the limit. The third still found new issues, and all of its high and medium ones are fixed and tested. **No high or medium issue is open.** The reviewers have not seen the fixes made after round 3. What is left is low, and listed in [Left open](#left-open).

| Round | High | Medium | Low |
|---|---|---|---|
| 1 | 19 | 55 | 32 |
| 2 | 2 | 16 | 25 |
| 3 | 2 | 5 | 5 |

Several reviewers often raised the same problem, so these counts are higher than the number of different problems. Round 3 shows the severities agreed after the reviewers read each other's work.

## Round 1

| Reviewer | High | Medium | Low |
|---|---|---|---|
| VC | 7 | 10 | 3 |
| DATA | 6 | 12 | 6 |
| DES | 0 | 11 | 14 |
| TECH | 2 | 11 | 6 |
| LAW | 4 | 11 | 3 |

The data officer also recalculated all 35 ventures and 110 rounds with separate code and found no differences. Many issues overlap, so they are grouped below.

### High issues and what was done

| Issue | What was wrong | What changed |
|---|---|---|
| LAW-1, DATA-02 | The × note joined a venture's last status to the date of its first closing step. Supie, Opum, Futureverse and Ubco got a wrong date for a liquidation or sale. | It now shows the event that happened on that date. A test spells out all ten. |
| LAW-2, VC-5 | "Stopped" was wrong for Ubco, which was bought from its receivers, and unproven for nanoLayr. | "Closed, sold or in administration", "Closing event", "First known round to receivership" and so on. |
| LAW-3, VC-3 | "Closest look-alikes" with a bold outcome read like a forecast for a living company. | "Raised a similar amount early on", a line saying it predicts nothing, and outcomes in ordinary grey text. |
| LAW-4 | No way to ask for a correction. | A correction link that appears once the owner sets an address. `python -m histories.ready` fails until then. |
| VC-1, DATA-05 | Totals left out "about", though 27 of 35 include converted money. | "About", "At least" and "At least about", each with one meaning everywhere. |
| VC-2 | Compare put NZ$ and US$ valuations side by side without a word. | A warning under the table, and US dollar amounts beside each round. Valuations are not converted (see disputes). |
| VC-4, DATA-06 | Three investors were shown as leading rounds, though the notes said the source didn't show that. | A note beside the name, and they are left out of "Investors who led". |
| VC-6, DATA-01 | Ubco's total was called a minimum though it may count US$10m twice. | "About", with "May count US$10m twice" under it. |
| VC-7 | The front page didn't say the list was hand-picked, so it seemed to show Australia winning. | The page says so at the top. |
| DATA-03 | "Money raised in the first 2 years" was not true: the clock starts at the first *known* round. | Reworded, with "at least" where money is missing. |
| DATA-04 | Dates known only to the year gave exact-looking months. | "Roughly", with a note about 1 July. |
| TECH-01 | The first confirmed fact would have made the tests fail. | The comparison leaves out the "checked" mark. |
| TECH-02 | The ten drawn rounds could be swapped unnoticed. | The check now knows their fingerprint. |

### Medium issues and what was done

| Area | Issues | What changed |
|---|---|---|
| Fairness | LAW-5, VC-10, LAW-6, VC-8, LAW-8, LAW-10, LAW-13, LAW-14, LAW-15 | "Entered liquidation" replaces "Liquidated". Heidi shows as "Active", with the job cuts as an event that names its publisher. A gap that assumed Futureverse sold tokens is gone. Winely's debt names who reported it. News dates say "reported". |
| Unchecked marks | LAW-7, LAW-9, LAW-20 | Marks on closing notes, matches, disagreements and gaps. Sources explains what "checked" means. |
| Sources | DATA-07, DATA-12, DATA-13, LAW-11, DATA-18 | "From earlier evidence" shows beside each such source. Three notes say no link was kept. "Active" admits it has no source. |
| Numbers in words | DATA-08, DATA-09, DATA-11, DATA-16, VC-13, VC-16 | "Valuation" replaces "Value after". Assumed currencies say so. Two totals carry a note about a larger reported figure. |
| Phones | DES-01, VC-14, TECH-10, DES-04, DES-11 | Source lists use the full width. The first venture shows on the first screen. Links are far enough apart for a thumb. |
| Charts | DES-02, VC-17, DES-03, DES-06, DES-08, VC-11, VC-12 | Names carry their colour and shape. Years stay in view, with lines down the page. A key appears when hollow marks or crosses are used. Opum shows a sentence and no empty chart. |
| Finding things | VC-9, DES-05, DES-09, DES-10, TECH-13 | The search box says "lead investor". Sources has a search. Back returns to the same place. |
| Closing details | DES-07, DATA-15 | How and when it closed sits in the headline figures. |
| Checking tool | TECH-03, TECH-04, TECH-05, TECH-06, TECH-12 | A person must type the id again at a keyboard. A confirmation lapses if the source or status changes. |
| Code | TECH-07, TECH-08, TECH-09, TECH-11, DATA-14 | The timeline survives new year. A build always remakes the data. Slips in a file give a sentence with a line number. Many more rules and tests. |

DATA-10, DATA-17 and DATA-22 were about facts and rules, so they were left as [ideas for the owner](#ideas-for-the-owner). The low issues were fixed, except those in [Left open](#left-open).

### Disputes and how they were settled

| Dispute | Settled |
|---|---|
| "Closed or insolvent" (VC, DATA, LAW) or something else (TECH) | "Closed, sold or in administration". The sources show appointments, not that every company was insolvent. The three who suggested it withdrew it. |
| Convert valuations to US$ (VC) or not (DATA) | Not converted. The site itself calls its rates too rough to quote. Left as an idea for the owner. |
| "No news found since November 2021" (LAW) | "Last report found: Nov 2021" (DATA). The first claims a search nobody recorded. |
| Explain why Partly's totals differ (DATA) | Give the sum and don't guess at a publisher's mistake (VC, LAW). |
| "About 53 months" or "roughly 53 months" | "Roughly" (TECH), because "about" already means converted. |
| Let search find every investor in a note (VC) | Change the label (TECH). Searching notes would also match words that only contain the letters. |
| Move chart names off every line (DES) | Give each name its colour and shape (TECH). Simpler, and it removes the confusion. |
| Add the missing source links (DATA) | Only if the original package held them (TECH, LAW). It didn't, so the notes say so. |
| Exceptions for one company in the code | In that company's data file (TECH), where the next editor will see them. |
| About ten new notes on one page | One short line beside a figure at most, and the rest on Sources (DES, LAW, VC). |


## Round 2

| Reviewer | High | Medium | Low |
|---|---|---|---|
| VC | 0 | 2 | 5 |
| DATA | 0 | 2 | 5 |
| DES | 0 | 4 | 5 |
| TECH | 1 | 6 | 5 |
| LAW | 1 | 2 | 5 |

Most of these were caused by round 1's fixes, which is why the work was reviewed again. The data officer recalculated everything once more and again found no differences.

### High issues and what was done

| Issue | What was wrong | What changed |
|---|---|---|
| LAW-22 | A new chart note about incomplete early amounts could be read as money going astray at the company. | The note now says what this site doesn't have. A test keeps the old words out. |
| TECH-20 | A wrong amount couldn't be corrected by following the README, because a test refused any changed number. | A corrected fact is one listed line. The test undoes the listed changes and compares everything else. |

### Medium issues and what was done

| Issues | What was wrong | What changed |
|---|---|---|
| VC-21, DES-26, TECH-26, DES-02 | The shape beside each chart name looked like one more round, and a name could sit on another venture's line. | A short coloured bar under the name. Names move clear of lines and other names. A test tries every set of three. |
| VC-22, DATA-29, DES-27, TECH-23 | On phones, "Start" and "1 year" printed on top of each other. | Plain numbers, with "Years" once at the left. The screen check now fails on overlapping labels. |
| DATA-28, DES-28 | The running total left out "at least" when the total had it. | Both say the same. |
| TECH-21, LAW-23 | A fact marked wrong didn't stop the site being called ready, unless it was one of the 25 on the list. | Any fact marked wrong stops it. |
| TECH-22 | Rewording two notes would have meant checking all 110 rounds. | `wrong` is only for wrong facts. The README says so. |
| LAW-24 | The spot-check asked people to confirm the stored word "Liquidated", which the site no longer shows. | It asks about the status the site shows. |
| TECH-25 | In the tables, closings were marked unchecked but rounds weren't. | Each venture's rounds carry the mark. |
| TECH-24 | Some notes and unchecked marks could vanish without a test failing. | New tests cover every note, gap, disagreement and mark. |

### Disputes and how they were settled

| Dispute | Settled |
|---|---|
| Colour the chart names, or put a bar under them | A bar. Orange and green are too pale for small text. |
| "At least about" is two doubts in a row (VC) | Kept. Each word says a different thing. |
| Show "Last report found" on two more ventures (DATA) | Not added. Both have undated sources that may be newer. |
| Use the longer group name as the table heading (LAW, about its own earlier wording) | Kept "Closing event". The longer one would appear under 25 live companies as "None found". |
| A shorter group name in the phone menu, or a wider menu | A wider menu, so the wording stays the same everywhere. |

The low issues were fixed too, except those in [Left open](#left-open).

## Round 3

| Reviewer | High | Medium | Low |
|---|---|---|---|
| VC | 0 | 0 | 1 |
| DATA | 0 | 0 | 1 |
| DES | 0 | 0 | 2 |
| TECH | 2 | 4 | 2 |
| LAW | 0 | 0 | 1 |

These are the counts before the reviewers read each other's work. They then raised DES-34 from low to medium, and treated LAW-30 as part of TECH-36. The data officer recalculated 945 figures and their wording, and none differed.

The technology officer's issues were nearly all about the next job. The tests passed today, but would have failed as soon as someone confirmed or corrected a fact.

### High issues and what was done

| Issue | What was wrong | What changed |
|---|---|---|
| TECH-32 | Confirming a fact in the spot-check made the site's tests fail. | Each mark is compared with that fact's own record. |
| TECH-33 | The first corrected fact still broke two tests. | Those tests start from the original facts. |

### Medium issues and what was done

| Issue | What was wrong | What changed |
|---|---|---|
| TECH-34, DATA-35 | A new facts date, round or venture broke tests with typed counts, and the README didn't explain. | Counts come from the data. The README names the few tests that keep real figures. Ventures and sources can be taken out too. |
| TECH-35 | A drawn round that never happened couldn't be taken out. | It can, once a person marks it wrong. It still counts as wrong. |
| TECH-36, LAW-30 | After the spot-check, Compare would say both that a status was checked and that nobody had checked it. | The sentence now follows what has been checked. |
| TECH-37 | The marks for partly checked ventures weren't tested. | Tests read the words on each round, in every table. |
| DES-34 | In 29 of 5,984 sets of three on a phone, a live company's name sat beside a closed company's ×. | Names keep away from the ends of other lines. A test tries every set. |

**How the fixes were tested.** In 14 temporary copies, facts were confirmed (one, 25 and all 140), corrected, added and removed by following the README. Both test suites passed in 13. In the other, a corrected Halter amount failed the two tests that hold Halter's real figures, as the README says it will. Separately, the code was broken in 14 ways, one at a time, and the tests caught all 14.

### Disputes and how they were settled

| Dispute | Settled |
|---|---|
| Is DES-34 low (DES, TECH) or medium (VC)? | Medium. It can suggest that a live company closed. |
| Is a small penalty enough to fix DES-34? (TECH measured that it wasn't) | A penalty near another line's end is. The test finds none left. |
| Leave "status" out only when every venture is checked (TECH), or have a third sentence for mixed sets (LAW, DES, DATA, VC) | The third sentence. A closed venture beside a live one is the common case. |
| Accept any "checked" wording in the tests (TECH's trial fix), or compare mark by mark (DATA) | Mark by mark. The looser test would have missed swapped marks. |
| Let a listed change take out ventures and sources too, or only rounds and events (TECH) | Ventures and sources too. A company may ask to be removed. |

VC-28 and DES-35 (a long source looked like two), TECH-38 (rules without a test) and TECH-39 ("Series Seed" was refused) were low, and are fixed.

## Left open

All are low.

| Issue | Why it was left |
|---|---|
| DATA-30: under "Raised a similar amount early on", "at least" covers the whole venture, even if the gap came later | It is cautious, not wrong. The files don't say when missing money came in. |
| DATA-32: Crimson Education and Tracksuit don't show "Last report found" | They have undated sources that may be newer. |
| DATA-34: a US$ amount typed ten times too big passes the check | There is no second currency to compare it with. The README asks for a second look. |
| LAW-16: closing notes don't give the legal company's name, such as Winely Limited | The linked notice shows it. |
| TECH-18, in part: the README and guides give typed counts | Update them by hand when a venture is added. |
| VC MISS-5: notes on partial amounts, such as Airwallex's Series F, show only on the venture's own page | They are too long for the timeline and tables. |
| LAW-28, in part: matched ventures always say "Not checked by a person" | It can only be too cautious. |
| TECH-29, in part: a closing note is cut at its first full stop | Right for all ten today. |
| VC-18: "Not disclosed" or "Not found" | It depends on what each source said, so it is a question about facts. |

## Ideas for the owner

Reviewers couldn't change facts, calculation rules or the no-odds rule. These need your decision.

**Facts**

- Remove the three doubtful lead investors from the data. The site already leaves them out of "Investors who led".
- Find out whether Ubco's June 2021 convertible note became part of a later round. If so, US$10m should come off its total.
- Decide whether the totals of Ideally and Futureverse are minimums. Sources give larger figures.
- Take First AML's September 2020 release off its Series B sources. It is about an earlier round.
- Confirm Halter's Series A date and Crimson's 2016 lead, "Tiger", where sources differ.
- Find a second source for closings that rest on one report.
- Correct the stored statuses to match the wording shown, such as "Active, cut staff" and "Liquidated".
- Confirm that stories behind a paywall were read in full.
- Consider collecting investors who took part without leading. That would be new data.

**Rules**

- Decide which ventures count as having early rounds missing: Neara, Tracksuit, Ivo, Halter, Q-CTRL and First AML are the ones to look at.
- Closed ventures match more easily than live ones. They fill 21 of the 84 places under "Raised a similar amount early on".
- Decide whether valuations should also be shown in US dollars, ideally with a reported figure.
- Decide how exact halves should round.
- Mark each round by type (shares, convertible note, grant).
- Consider fewer grey lines on the charts.

**Before publishing**

- Set a correction address, finish the spot-check, and ask a New Zealand lawyer to read the pages about closed companies.
- Decide how much becomes public. A public repository shows the stored statuses, older wording and the full history. A private repository or a fresh history would avoid that.
- The Sources page names Venture Evidence Explorer, which may lead people to you.
- Read Cap Table NZ's terms before using it for more than links.
- Decide how often to update the facts.
- Consider spot-checking Halter's Series F and Heidi's job cuts too.
- Consider running the checks on pushes to `main`, and automatic updates for libraries.
