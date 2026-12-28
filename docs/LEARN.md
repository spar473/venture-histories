# Learn Venture Histories

This guide is for someone who has to explain the project aloud. It needs no coding knowledge. Every worked example uses the real numbers in this repository, with facts as of 25 December 2026.

**In one breath:** Venture Histories shows how 51 real New Zealand and Australian ventures raised money, on one timeline, with a source for every round. Eleven of them closed, were sold or went into administration. It shows what was reported and what is missing. It doesn't predict anything.

## Contents

1. [The story from data to screen](#1-the-story-from-data-to-screen)
2. [Every calculation](#2-every-calculation)
3. [Every screen](#3-every-screen)
4. [How it was built, and what the reviews changed](#4-how-it-was-built-and-what-the-reviews-changed)
5. [Words worth knowing](#5-words-worth-knowing)

## 1. The story from data to screen

```text
  News stories, company releases, public notices
                    |
                    |  an AI read them and wrote down short facts
                    v
  data/             the facts: one file per venture, plus the list of sources
                    |
                    v
  check.py          the data check: stops everything if a fact breaks a rule
                    |
                    v
  calculate.py      works out every number (totals, months, matches)
                    |
                    v
  present.py        turns numbers into the exact words and positions shown
                    |
                    v
  site.json         one file with everything the site needs
                    |
                    v
  site/             draws the pages. It does no sums on the facts.

  Beside all this:  spot_check.py, where a person compares facts with their sources
```

What to remember about each step:

- **Facts live in one place.** Halter's rounds are in `data/ventures/halter.json`, and nowhere else is edited. The spreadsheets in `data/tables/` are copies made by the computer.
- **The data check comes first.** It asks things like: does every round have a source? Is any date later than the facts date? Does the US dollar figure match its rate? One broken rule stops the build.
- **Python does the sums and the site does the drawing.** So there is one place to look when a number seems wrong, and a test can compare it with the original.
- **The clock never matters.** "Now" is always the facts date, such as 25 December 2026. The site shows the same numbers next year, until someone updates the facts.
- **Every round and event links to its sources.** Which facts a person has confirmed is recorded in `checks/results.json`, not on the site. See section 2.11.

## 2. Every calculation

One venture, **Partly**, is used for most of these, so you can follow it from start to finish. Its rounds:

| Round | Date | Amount | In US dollars |
|---|---|---|---|
| Seed | 8 Oct 2020 | NZ$1.7m | about US$1.11m |
| Pre-Series A | 12 Oct 2021 | NZ$3.7m | about US$2.56m |
| Series A | 13 Dec 2022 | NZ$37m | US$21m (reported) |
| Series B | 23 Jun 2026 | US$50m | US$50m |

Each calculation lists the code first, then its test. All the code is in `histories/` and all the tests are in `tests/`.

### 2.1 Turning part of a date into a day

**Why:** some reports give only a month or a year, and you can't count days from "2021".

**Rule:** a year alone counts as 1 July. A month alone counts as the 15th.

**Worked example:** Marloo's pre-seed is "April 2024", so it counts as 15 April 2024. Sunfed's first round is "2016", so it counts as 1 July 2016.

**Code and test:** `as_day` in `dates.py`. Test: `test_running_total_with_day_month_and_year_dates`.

**Limits:** a year-only date can be about six months out. Any length of time that uses one is marked "roughly". The screen always shows only what is known ("2016", never "1 Jul 2016"). Of the 157 rounds, 148 have a full date, 6 have a month and 3 have only a year.

### 2.2 Months between two dates

**Why:** ventures started in different years. Counting months from each one's first round lets you line them up.

**Formula:** days between the dates ÷ 30.4375, to one decimal. (30.4375 is 365.25 ÷ 12, the average month.)

**Worked example:** Partly's Seed to Series A.

1. 8 October 2020 to 13 December 2022 is 796 days.
2. 796 ÷ 30.4375 = 26.15.
3. To one decimal: **26.2 months**. The screen shows "26 mo".

**Code and test:** `months_between` in `dates.py`. Test: `test_running_total_with_day_month_and_year_dates`.

**Limits:** these are mostly the dates rounds were *announced*. Money often arrives months earlier.

### 2.3 Converting to US dollars

**Why:** you can't add NZ$, A$ and US$ together.

**Rule:** use the first of these that is known, to two decimals.

1. The US dollar amount a report gave.
2. Amount × a central bank's rate for the day of the round. Banks set no rate at weekends, so then it is the last working day's.
3. Amount × that year's average rate, when the day isn't known.

If a report prints only "$" and doesn't say which dollars, there is no step 4. The amount is shown as reported, its dot is hollow, and it isn't converted or added up. That is 22 of the 157 rounds.

**Worked example:** Partly, then Sunfed.

1. Partly's Series A: a report gave US$21m, so that is used and there is no "about".
2. Partly's seed, 8 October 2020: the Reserve Bank of New Zealand's rate that day was 0.65505. 1.7 × 0.65505 = 1.1136, so **about US$1.11m**.
3. Partly's pre-Series A, 12 October 2021: the rate was 0.6927. 3.7 × 0.6927 = **about US$2.56m**.
4. Sunfed's first round is dated only "2016". The average for 2016 was 0.69776. 1.2 × 0.69776 = **about US$0.84m**. It is the only round that needs a yearly average.

**Code and test:** the converted amounts are stored with the facts, and `_money` in `check.py` recalculates each one. A day's rate, and the bank it came from, sit beside the round. Yearly averages are in `data/currency_rates.json`. Tests: `test_a_known_day_uses_that_days_rate` and `test_an_unknown_day_uses_the_yearly_average`.

**Limits:** the day is usually when the round was announced. The company may have been paid on another day, at another rate. For 23 rounds the European Central Bank's rate is used, because the New Zealand or Australian bank's own file couldn't be opened. Of 42 daily rates compared with the European one, 40 were within 1%. Valuations are not converted. They are shown in the currency reported.

### 2.4 Running total and total raised

**Why:** this is the main line on the charts.

**Formula:** add each round's US dollars, in date order. An undisclosed amount adds nothing. So does a round marked as part of another round.

**Worked example:** Partly.

| Round | Adds | Total so far |
|---|---|---|
| Seed | 1.11 | 1.11 |
| Pre-Series A | 2.56 | 3.67 |
| Series A | 21 | 24.67 |
| Series B | 50 | **74.67** |

Shown to three figures: **About US$74.7m**.

**Code and test:** `running_total` in `calculate.py`. Tests: `test_undisclosed_amount_leaves_the_line_flat_and_the_total_a_minimum` and `test_round_not_counted_stays_out_of_the_total_and_the_line`.

**Limits:** it can only add what was found. Opum's amounts were never disclosed, so its total is "Not known", never zero. Ubco's total may count US$10m twice, and its page says so.

### 2.5 The careful words: "about", "at least", "roughly"

**Why:** a bare number looks more certain than it is.

| Word | Meaning |
|---|---|
| About | Some of the money was converted at an exchange rate |
| At least | This site doesn't have every amount |
| Roughly | The time rests on a date known only to the year |

**Worked example:** Halter's seed amount was never disclosed, so its total is a minimum: "at least". Its Series A was in NZ dollars and converted: "about". Together: **At least about US$656m**.

**Code and test:** `hedge`, `roughly` and `_sum_words` in `present.py`. Tests: `test_total_words`, `test_the_last_running_total_says_the_same_as_the_total` and `test_roughly_when_only_a_year_is_known`.

**Limits:** the words say there is doubt, not how much.

### 2.6 How long a venture has been followed

**Why:** it says how much history there is to look at.

**Formula:** months from the first known round to the facts date. For a venture that closed or was sold, months to the first step in that.

**Worked example:** Winely.

1. First known round: 29 October 2020.
2. Shareholders appointed liquidators on 17 November 2025.
3. That is 1,845 days. 1,845 ÷ 30.4375 = 60.6 months.
4. 60.6 ÷ 12 = 5.05, shown as **5.1 years**.

**Code and test:** `followed_for` in `calculate.py`. Tests: `test_one_round_venture_runs_to_the_facts_date` and `test_stopped_venture_ends_when_it_stopped_not_at_the_facts_date`.

**Limits:** it starts at the first round *found*, not the day the company was founded.

### 2.7 Time between rounds, and the middle value

**Why:** founders and investors often ask how long it takes to get from one round to the next.

**Formula:** months between the first round with each label. Extensions count as part of their round. The middle value (the median) is the one halfway down the sorted list.

**Worked example:** Seed to Series A. Partly took 26.2 months. The 13 ventures here with both rounds, sorted:

7.9, 9.9, 10.1, 12.5, 14.0, 17.9, **18.1**, 18.9, 26.1, 26.2, 28.5, 29.4, 47.6

With 13 numbers the seventh is in the middle: 18.1, shown as **18 months**. With an even count there are two in the middle, and the site takes the number halfway between them.

**Code and test:** `time_between_rounds` and `middle_values` in `calculate.py`. Tests: `test_time_between_rounds_uses_the_first_round_with_each_label` and `test_middle_values`.

**Limits:** 13 hand-picked ventures are not a market average. Only ventures that *made* the step are counted, so ones that never raised again are invisible here. That makes the middle value look better than real life.

### 2.8 Raised a similar amount early on

**Why:** it helps you find another history worth reading beside this one.

**Rule:**

1. Take the money raised by month 24. If the venture is younger, use its age now.
2. Leave out ventures whose early rounds are missing (20 of them) and any with no known money by then.
3. Leave out a live venture unless there are at least 12 more months of its history to see. Closed ones don't need this.
4. Closeness = |ln(theirs ÷ ours)|. Pick the three smallest.

`ln` is the natural logarithm. It is used so that half as much and twice as much count as equally far away. With plain subtraction, US$2m would look closer to US$4m than US$8m does, though both are a factor of two.

**Worked example:** Partly had raised 1.11 + 2.56 = US$3.67m by month 24.

| Venture | By month 24 | Theirs ÷ ours | Closeness |
|---|---|---|---|
| Heidi | US$3.62m | 0.99 | **0.014** |
| Ideally | at least US$3.81m | 1.04 | **0.037** |
| Supie | US$4.27m | 1.16 | **0.151** |
| Carepatron | US$4.98m | 1.36 | 0.305 |

So Partly's three are Heidi, Ideally and Supie. Carepatron is the next closest. Ideally's first round isn't counted, because its report doesn't say which dollars.

**Code and test:** `look_alikes` in `calculate.py`. Tests: `test_look_alikes_are_the_three_closest_by_ratio`, `test_young_venture_is_matched_at_its_own_age` and `test_look_alike_must_be_followed_a_year_longer_or_have_stopped`.

**Limits:** it compares size only, not industry, quality or timing. Closed ventures appear a little more often, because rule 3 lets them in more easily. **It says nothing about how any of them will do**, and the page says that too.

### 2.9 Where a dot sits on the timeline, and how big it is

**Why:** the front page puts 51 histories on one picture.

**Formulas:** the timeline runs from 1 January 2014 to 1 January 2027, which is 13 years.

- Place = (years since the start of 2014) ÷ 13, as a percentage.
- Size in pixels = 5 + 7 × log₁₀(1 + US$ millions), kept between 6 and 26. An undisclosed amount is a hollow dot of a fixed size.

**Worked example:** Partly's seed, 8 October 2020.

1. That is day 282 of a 366-day year. 281 ÷ 366 = 0.768, so 2020.768.
2. 2020.768 − 2014 = 6.768. 6.768 ÷ 13 = **52.06%** of the way across.
3. Size: 5 + 7 × log₁₀(2.11) = 5 + 7 × 0.324 = **7.3 pixels**.

**Code and test:** `across` and `dot_size` in `present.py`. Test: `test_timeline_positions`.

**Limits:** ten times the money adds only about seven pixels. The key says "a little larger for more money", so nobody measures dots.

### 2.10 The height of a line on the money chart

**Why:** totals here run from under US$1m to US$1.7b. On an ordinary scale most lines would lie flat along the bottom.

**Formula:** a log scale. Height = ln(amount ÷ 0.5) ÷ ln(top ÷ 0.5), where the top is 1.5 times the largest total being drawn, and at least US$30m.

**Worked example:** Halter.

1. Top of the chart: 656.17 × 1.5 = US$984.3m.
2. After its Series A, US$5.41m: ln(10.82) ÷ ln(1,968.5) = 2.38 ÷ 7.58 = **31%** of the way up.
3. Today, US$656.17m: ln(1,312.3) ÷ 7.58 = 7.18 ÷ 7.58 = **95%** of the way up.

**Code and test:** `chartShape` in `site/src/parts/chartShape.ts`. This is the one formula in the site, and it only decides where to draw. Test: `grey lines are cut off at the edge of the chart` in `OneVenture.test.tsx`.

**Limits:** each line across is **ten times** the one below, so equal steps up are not equal amounts of money. The chart says so, and a table of the exact numbers sits under it.

### 2.11 The spot-check

**Why:** an AI gathered the facts, so a person should test a sample before anyone relies on them.

**Rule:** ten rounds were drawn at random from the first 110: two from each of the four groups then, and two from anywhere. Ten more were drawn from the 47 rounds added since. The 20 events that say how ventures closed or were sold are all checked too. If **more than one** round in either ten is wrong, every round must be checked.

**Worked example:** 157 rounds + 71 events = **228** facts to mark. 10 + 10 + 20 = **40** must be checked before publishing. All 40 are done. One of the twenty rounds was wrong, and has been fixed. `python -m histories.spot_check status` shows the count.

**Code and test:** `spot_check.py`. Tests: `test_spot_check.py`.

**Limits:** ten good rounds don't prove the others. They only make a high error rate unlikely. For example, if 30% of all rounds were wrong, you'd still see one or none wrong out of ten about 15% of the time.

### 2.12 How many rounds an investor led

**Why:** the Investors tab shows who was reported to lead which rounds.

**Rule:**

1. Take every round with a lead. Leave out one with a note that the lead is doubtful.
2. Split a joint lead into names. Each of them led the round.
3. Show two spellings of one investor under one name. `data/investor_names.json` lists them.
4. Count the rounds, and count each venture once.

**Worked example:** Main Sequence.

| Round | Lead, as stored |
|---|---|
| Morse Micro, Seed, 30 Oct 2017 | Main Sequence and Pan Group Australia |
| Morse Micro, Series A, 28 May 2019 | Main Sequence and Ray Stata |
| Advanced Navigation, Series A, 26 Nov 2019 | Main Sequence (CSIRO Innovation Fund) |

That is three rounds in two ventures: **2 ventures, 3 rounds**.

**Code and test:** `led` in `investors.py`. Tests: `test_investors.py`.

**Limits:** it counts only rounds on this site whose lead was reported. The list was picked by hand, so a higher count doesn't mean a better or busier investor. The amount beside a round is the whole round's. Nothing here says how much one investor put in.

## 3. Every screen

### 3.1 All ventures

![All ventures, on a wide screen](screens/all-ventures.png)

| Part | What it means | Where it comes from |
|---|---|---|
| Sentence under the heading | How the list was picked, and what it can't show | `_introduction` in `present.py` |
| Search and filters | Search looks at names and lead investors. Filters work together, and each choice says how many ventures it has | `_filters` in `present.py`, and `data/areas.json` |
| Each line | From the first known round to the facts date, or to closing or sale | Calculations 2.6 and 2.9 |
| Filled dot, hollow dot | A round. A round with no disclosed amount | The round facts |
| ×, or the word "sold" | × is the first step in closing. "Sold" means another company bought it, and nothing here says it closed. Only Aether has this | The event facts |
| Total raised | Every known amount added up in US dollars. Below it, the same money in the currencies the reports gave | Calculations 2.4 and 2.5, and `as_reported` in `present.py` |
| Show as a table | The same facts as text, for anyone who can't use the picture | The same file |

**Someone might ask: "So is Australia better at growing ventures?"**
"This can't tell you. The list was picked by hand. All 7 Australian ones were picked after reaching Series C, and all 11 that closed or were sold are from New Zealand. That's how the list was made, not what happens in each country."

### 3.2 One venture

![Halter's page: figures, chart and similar ventures](screens/venture.png)

![Halter's rounds, each with its sources](screens/venture-rounds.png)

| Part | What it means | Where it comes from |
|---|---|---|
| Lines under the name | Where the sources are, and which facts have no report of their own | The site, for every venture |
| Four figures | Total raised, latest round, latest known valuation, time followed | Calculations 2.4, 2.5 and 2.6 |
| Money raised over time | This venture in black, most of the others in grey | Calculations 2.4 and 2.10 |
| Raised a similar amount early on | Three histories to read next | Calculation 2.8 |
| Every known round | Newest first, each with its sources | `data/ventures/` and `data/sources.json` |
| Time between rounds | Black is this venture, grey is the middle one here | Calculation 2.7 |
| Where sources disagree, Still to find | Conflicts and gaps, in the open | The venture's file |

A source marked "Headline only" was not opened.

**Someone might ask: "Partly is matched with Supie, which closed. Are you saying Partly will close?"**
"No. It only means both had raised a similar amount two years after their first known round. It's a reading suggestion, not a forecast. The page says so right there."

**And: "Why does Opum say 'Not known' and not zero?"**
"It did raise money. Nobody published how much. Zero would be false."

### 3.3 Compare

![Three ventures compared on a wide screen](screens/compare.png)

![The same comparison on a phone](screens/compare-phone.png)

| Part | What it means | Where it comes from |
|---|---|---|
| Pickers | Two or three ventures. The page address is a link to that comparison | The address itself |
| Chart | Each line starts at that venture's first known round, not on a shared date | Calculations 2.4 and 2.10 |
| Colour and shape | Circle, square, triangle, so nobody needs to tell colours apart | `Mark.tsx` |
| Key facts | The same facts as each venture's page. On a phone, one card each | The same file |
| Time between rounds | Coloured bars, and grey for the middle one here | Calculation 2.7 |

**Someone might ask: "Halter's valuation is 9.7 billion and Partly's is 500 million. So Halter is worth 19 times more?"**
"Careful. Halter's is in NZ dollars and Partly's is in US dollars. The site shows each as it was reported, and warns about this under the table."

### 3.4 Investors

![The Investors tab: a dot for each round an investor led](screens/investors.png)

![Blackbird's page, with every round it led](screens/investor.png)

| Part | What it means | Where it comes from |
|---|---|---|
| The lines under the heading | How many rounds have a reported lead, and why the rest are left out | `_who_led` in `present.py` |
| Led in two or more ventures | One row each. A dot is a round it led, sized by the whole round | Calculations 2.9 and 2.12 |
| Led in one venture | The investor, the venture and the round | Calculation 2.12 |
| Search | Finds an investor, or everyone who led a round of a venture | `_investor_view` in `present.py` |
| One investor | Every round it led, newest first, with who else led and the sources | The same file |

**Someone might ask: "Blackbird led the most rounds here. So is it the best investor?"**
"This can't tell you. The ventures were picked by hand, and many leads were never reported. It shows who led these rounds, not who invests well."

### 3.5 Payoff

![Payoff, with its example numbers](screens/payoff.png)

| Part | What it means | Where it comes from |
|---|---|---|
| Your deal | Five numbers a visitor types. The ones shown are examples, not a real company's | The visitor |
| It must sell for about | Return wanted × valuation after the round ÷ the share kept through later rounds | `payoff.ts`, checked against `payoff.py` |
| It runs out in about | Money raised ÷ net spending a month | The same |
| The 18 months beside it | The middle time from seed to Series A on this site | Calculation 2.7 |

**Worked example:** a US$0.25m cheque at US$10m buys 2.5%. Three later rounds each give up 20%, so 0.8 × 0.8 × 0.8 = 51.2% of that is left: 1.28%. To get 10 times the money back, the company must sell for 10 × 10 ÷ 0.512 = **US$195.3m**.

**Someone might ask: "Why can't I pick Halter and see its return?"**
"Because that would read as advice about a real company. This page only uses what you type."

### 3.6 Sources

![Sources](screens/sources.png)

| Part | What it means | Where it comes from |
|---|---|---|
| The notes at the top | How the facts were gathered, and their limits | `data/collection.json` |
| The counts | 408 sources: 394 pages read, 1 seen only as a headline, 13 from earlier evidence | `data/sources.json` |
| The list | Who published it, when, when it was opened, and which ventures it supports | The same file |
| Venture firms | 27 New Zealand firms that were looked at | `data/venture_firms.json` |

**Someone might ask: "An AI collected this. Why should I believe it?"**
"You don't have to. Every round links to where it came from, so you can check it yourself."

## 4. How it was built, and what the reviews changed

### Build order

| Step | What was added |
|---|---|
| 1 | The facts in one file per venture, their sources, and the data check |
| 2 | Every calculation in Python, compared with the original numbers |
| 3 | The site and its first page, All ventures |
| 4 | One venture |
| 5 | Compare, and a check that opens every page in a real browser |
| 6 | Sources |
| 7 | The spot-check tool, and one command that runs every check |
| 8 | The ten rounds drawn at random for a person to check |
| 9 | Fixes from three review rounds, and these guides |
| 10 | A second round of AI research, which corrected and filled in many facts |
| 11 | Sixteen more ventures, the Payoff page, and fewer words on every page |
| 12 | A second ten rounds to check, and closings compared with the official register |
| 13 | Filters, original currencies, and the Investors tab |

### The main decisions

All of them are in [DECISIONS.md](DECISIONS.md). These are the ones people ask about:

- **All sums in Python, none in the site.** One place to check. (13) Payoff is the one exception, because it runs on what a visitor types. (86)
- **The original numbers are kept and compared by a test.** A change by accident can't go unnoticed. (14)
- **Links use `#`.** The site can sit on free hosting with no server. (18)
- **The font comes with the site.** Loading it from Google would tell Google about every visitor. (19)
- **New colours for dark mode.** The first set had a blue and a green that some colour-blind readers couldn't tell apart. (23)
- **Ten rounds drawn once, and kept on record.** Nobody can redraw until the answer looks good. (31)
- **A person must type the confirmation.** The computer can't mark its own work as checked. (33, 49)
- **A central bank's rate for the day.** The first version used one rough rate a year. (70)
- **"Sold" is not ×.** Aether was bought by Ideally. A × would have said it closed. (72)

### What the reviews changed

Five AI reviewers, each playing a senior role, looked at every screen three times. They are not real executives. [REVIEW.md](REVIEW.md) has everything they found. The changes that mattered most:

- **Closing dates.** The site had joined a company's final status to the date of its first closing step, so some liquidations had the wrong date. Now each step keeps its own date.
- **"Stopped" went.** Ubco was sold, and nobody then knew how nanoLayr's administration would end. The group is now "Closed, sold or in administration".
- **"Closest look-alikes" went.** Beside a closed company it read like a forecast. It is now "Raised a similar amount early on", and says it predicts nothing.
- **"About" and "at least" appeared.** Most totals include converted money, and some leave out amounts nobody published.
- **The front page says how the list was made,** so nobody thinks it compares two countries.
- **"Money is missing" went.** The site's record was incomplete. It wasn't the company's money that had gone missing, so the site now says that some early money isn't known.
- **A fix can cause a fault.** Round 1 asked for a shape beside each chart name. Round 2 saw that it looked like an extra round. That is why the reviews were repeated.
- **The tests now allow for the next job.** Round 3 found that confirming or correcting a fact would have made them fail. Now they pass before, during and after a person's check.

## 5. Words worth knowing

| Word | Meaning |
|---|---|
| Venture | A young company trying to grow fast, usually with investors' money |
| Round | One time a venture raised money |
| Seed, Series A, B, C | Usual names for rounds, from earliest to later |
| Extension | More money added to a round after it was announced |
| Lead investor | The one that sets the terms, and usually puts in the most |
| Valuation | What the round's price says the whole company is worth |
| Convertible note | A loan meant to turn into shares later |
| Receivership | A lender has someone take control to get its money back |
| Voluntary administration | Someone independent runs the company while its future is decided |
| Liquidation | Someone sells what the company owns, pays who it can and closes it |
| Median | The middle value of a sorted list |
| Log scale | A scale where each step up multiplies, instead of adds |
