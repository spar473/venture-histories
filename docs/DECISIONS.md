# Decisions

Choices made while building, with the reason for each. Newest steps are at the end.

## Setup

1. **The original hand-over package is not in the repository.** It names its author. The folder `handoff/` is ignored by git, and only the data and one reference file were copied out of it.
2. **Commits use a GitHub noreply address, and the account handle as the author name.** The noreply address already contains the handle, so this adds nothing new, and it keeps a real name out of the history.

## Data

3. **Each venture has one file in `data/ventures/`.** Sources, currency rates, industries, the facts date, venture firms and collection notes have their own files. Two people can then edit different ventures without touching the same file.
4. **Rounds and events have a permanent `id`, such as `halter-r2`.** Spot-check results need something to point at that stays the same when a date or label is corrected.
5. **Events have a list of `types`, not a single type.** Futureverse entered receivership and administration on the same day, so one type would lose a fact. The types are closure, receivership, administration, liquidation, sale, funding, valuation and company news.
6. **`total_usd_m` was removed from the venture files.** It is a sum of the rounds, so Python works it out. The check against the reference numbers proves nothing was lost.
7. **Converted US dollar amounts stay in the files, and the check recalculates each one.** They are part of the original facts file. The check fails if one stops matching its rate. (Decision 70 changed which rate.)
8. **`total_is_minimum` stays as a stored fact.** For seven ventures it is true because a source hints at missing money, although every listed round has an amount. A formula could not know that.
9. **An unknown event date is stored as `null`.** The package used an empty text. One event had no date: Advanced Navigation's early Our Innovation Fund investment. Its year has since been found.
10. **Exaba's round note now says its lead investor rests on Cap Table NZ alone.** The lead itself is unchanged.
11. **The check has a few rules beyond the ones asked for.** Ids must be unique, no date can be later than the facts date, a stop date must match a closing type of event, and an amount can never be zero.
12. **CSV tables are generated into `data/tables/`.** A test fails if they no longer match the facts, so they can't go out of date unnoticed.

## Calculations

13. **Numbers and wording are separate.** `histories/calculate.py` makes the numbers, in the same shape as the reference file. `histories/present.py` turns them into the words and positions the site shows. The site does no arithmetic on facts.
14. **The reference numbers are compared in full by a test.** No number differs. The only differences are wording and one empty date, and the test lists each one with its old text, new text and reason. New fields are ignored, and so is `human_checked`, because a person must be able to change it.
15. **Middle values round the way the reference does.** Python rounds an exact half to the even number. No current middle value is an exact half, so nothing shown is affected.
16. **Year-only dates sit at 1 July on the timeline,** as the specification says. The prototype drew them two weeks later.
17. **A look-alike line uses the venture's real age.** Exaba is 6.5 months old. The prototype said "6 months" in one place and "7 months" in another. Both now say 7. The matching itself is unchanged.

## The site

18. **Links use the part after `#`,** such as `#/venture/winely` and `#/compare/halter/partly`. GitHub Pages has no server rules, so ordinary paths would show "not found" on reload.
19. **The Inter font is bundled.** The prototype loaded it from Google, which tells Google about every visitor.
20. **Industry is a dropdown with a count beside each name.** Of the 21 industries, 13 have one venture, so buttons would fill the screen.
21. **All ventures has a "Show as a table" button.** It lists every round's date and amount, for anyone who can't use the drawing.
22. **Look-alike and round labels keep the prototype's wording.** New wording was only added for the requested changes and fixes.
23. **New dark comparison colours: `#4f83e0`, `#d2601f`, `#2fb780`.** The prototype's dark set failed a colour-blindness check: blue and green differed by only 3.6 for readers with tritan colour blindness, where 8 is a comfortable gap. The new set scores 9.0 or more for all three types. The approved light set is unchanged. It passes for red-green colour blindness and scores 6.7 for tritan, so colour can't be the only signal.
24. **Each compared venture also has its own shape:** circle, square or triangle. This covers the light set's weaker pair, and printing in black and white.
25. **A yearly rate note sits under the rounds table,** because amounts marked "about" are too rough to quote. (Reworded by decision 70.)
26. **A venture with no known amounts shows a sentence instead of an empty chart.** Only Opum needs it.
27. **Compare keeps its choices in the link.** Picking a venture replaces the address without adding Back steps, so Back leaves the page in one press.
28. **A comparison always has two or three ventures.** A link with fewer is filled from the starting set, and a link naming an unknown venture says so.
29. **`npm run screens` checks real pages in an installed Chrome or Edge.** It covers 360 px and desktop, light and dark, and fails on sideways scrolling, weak contrast, page errors or contact with another site. It isn't part of the pull request checks, which stay as asked: data check, tests, type check and build.
30. **Sources also lists which ventures each source is used for,** and calls the 13 sources that came from the earlier project "From earlier evidence". They were neither read nor seen as headlines in this round of research.

## Spot-checks and checks

31. **The ten rounds were drawn once, on 23 December 2026.** Two come from each group and two from anywhere. The file keeps the random seed and the list drawn from, so anyone can repeat the draw. The data check compares the file with a fingerprint in the code, so it fails if the file is missing, edited or drawn again. This catches accidents. Git history is the record against a deliberate change.
32. **Fifteen closing events are checked, not thirteen.** Ubco's sale and nanoLayr's administration update are included, because the status shown for each depends on it.
33. **Only the spot-check command can set `human_checked`.** The data check fails if it was set by hand, or if a confirmed fact was edited afterwards.
34. **A round marked wrong still counts as wrong after it is fixed.** The rule "more than one wrong means check them all" is about how good the research was, and a fix doesn't change that.
35. **One command runs every check:** `python run_checks.py`. Pull requests use the same one, so passing locally means the same as passing there.

## After the first review

The full reviews and how each dispute was settled are in [REVIEW.md](REVIEW.md).

36. **Stored facts did not change. Their wording on the screen did.** Statuses, leads, amounts, dates and totals are as they were given. Where the stored word says more than the sources do, `histories/present.py` shows a careful one: "Liquidated" is shown as "Entered liquidation", because the sources show liquidators being appointed and not the end of the process.
37. **Heidi's status is shown as "Active", not "Active, cut staff".** It was the only live company with bad news as its permanent label. The report is still listed as an event, with its source.
38. **How a venture closed is always shown as an event with that event's own date.** The site used to join the last status to the first date, which gave four companies a wrong date.
39. **"Stopped" became "Closed, sold or in administration".** Ubco was bought from its receivers, and nanoLayr's result is unknown. "Insolvent" was rejected because the sources don't show it for every company. The internal group id is still `stopped`.
40. **"Closest look-alikes" became "Raised a similar amount early on",** with the line "This says nothing about how any of them will do." The matching rule and "Size only, not industry" are unchanged. Compare says something similar, because the button leads there.
41. **The front page says how the list was made.** All the Australian ventures reached Series C and all the closed ones are from New Zealand, so a reader could draw a false conclusion. Python writes the sentence and drops it if the pattern stops being true.
42. **"About" means converted, everywhere.** Totals, running totals and look-alikes say it only when an amount in the sum was converted. "At least" means the site doesn't have every amount. "Roughly" is only for time that rests on a year-only date.
43. **Ubco's total says "About", not "At least".** It may count US$10m twice, so it isn't a safe minimum. The sum is unchanged.
44. **Special cases for one company live in its data file, not in the code.** The fields are `total_note`, `lead_note`, `place`, `valuation_currency_assumed` and `may_be_in_a_later_round`. The data check knows about them.
45. **Three investors are shown as "named as an investor, not as lead" or similar,** and are left out of "Investors who led" on Compare. The stored lead is unchanged.
46. **Valuations are not converted to US dollars.** A conversion is not what anyone reported, and people quote valuations. Compare warns that the currencies differ.
47. **Three notes name a source with no link, and now say so:** Dealroom (Advanced Navigation), Seedtable (Neara) and Wikipedia (Heidi). The package held no address for them, and none was guessed. (Advanced Navigation's now rests on its own release, and that note is gone.)
48. **There is a place for a correction address, and it is empty.** The site shows a correction link only once `data/corrections.json` holds an address. `python -m histories.ready` fails until then.
49. **`confirm` and `wrong` need a person at a keyboard,** who sees everything the confirmation covers and types the id again. A determined script could still get round it. The point is to stop accidents.
50. **A confirmation also covers the source's address, title and publisher,** and for a closing event the venture's status and stop date. It lapses if any of them changes.
51. **Back returns to the same place in the list.** A link opens a page at its top.
52. **Exact halves in four converted amounts round down by US$0.01m,** because of how computers store decimals (Halter's Series C and D, Crimson's Series D and Heidi's seed). The reference has the same values, so they were left alone. (No longer true: these amounts have new rates or reported figures.)

## After the second review

53. **The site says what it doesn't have, never that money "is missing".** Beside a company in receivership, "early money is missing" could be read as money gone astray. A test stops those words coming back.
54. **A corrected fact is one line in `tests/test_reference.py`.** The test undoes each listed change on a copy, then compares every number with the original. Before this, correcting one amount could not pass the tests at all.
55. **Any fact marked wrong stops `python -m histories.ready`,** whether or not it was one of the 25 to check.
56. **The spot-check shows the status the public reads.** It used to ask a person to confirm the stored word "Liquidated", which decision 36 says the sources don't show.
57. **A `wrong` result is for wrong facts only.** After a change of wording or a new link, a person just confirms again. Otherwise two tidied notes would have meant checking all 110 rounds.
58. **If a venture's total says "at least", so does each running total.** The files don't say when the missing money came in, so this is the only wording that is safe at every step. For the same reason "at least" stays on early amounts under "Raised a similar amount early on".
59. **On the Compare chart, names carry a coloured bar and not the venture's round mark.** The mark, added after the first review, looked like one more round. A name now moves until it is clear of every other line and name, and goes in the right margin if nothing nearer is free. It also keeps away from the end of any other line, so a live company's name never sits beside a closed company's ×. A test tries every set of three.
60. **"Last report found" stays on three ventures.** Two more have old dated sources, but they also have undated ones that may be newer.
61. **"Closing event" stays as the table heading,** though Ubco was sold. The longer group name would have put "Closed, sold or in administration: None found" under every live company on a phone.
62. **Tables say once per venture that its rounds are unchecked.** When a person has checked some but not all, each round gets its own mark.

## After the third review

63. **Tests compare each unchecked mark with that fact's own record.** Some used to expect "Not checked by a person" as fixed text, so the first confirmed fact would have made them fail.
64. **Tests that name or count real facts start from the original facts.** They undo the changes listed in `tests/test_reference.py` first, so a correction doesn't break them.
65. **A few site tests still hold real figures on purpose.** A test that reads its answer from the page's own data can't notice a wrong one. The README says which ventures they use.
66. **A drawn round that never happened can be taken out,** but only after a person records it as `wrong`. It still counts as one of the wrong ones, and `status` names it.
67. **Compare names only what is unchecked.** If some statuses have been checked, it says "or any status not marked as checked". A live company's status has no source, so it can never count as checked.
68. **The third round was the last.** Its fixes were tested, including on copies where facts were confirmed, corrected, added and removed. The reviewers did not look again.

## Changed by the owner

69. **"Not checked by a person" no longer appears beside every round and event.** The owner found it heavy, and wanted the links to the reports to stand out. The foot of every page now says that an AI gathered the facts, and how many a person has compared with their sources. A fact shows "Checked by a person" only once that is recorded, so the site never suggests that an unchecked fact was checked. This replaces decisions 62 and 67, and the unchecked marks asked for in the reviews. The spot-check, and `python -m histories.ready`, are unchanged.

## After the second round of research

A second AI pass, on 24 December 2026, looked for exact dates, missing rounds and official exchange rates. The owner approved these changes. Every changed fact is in `tests/reference/changes.json` with its old value and the reason. None has been checked by a person.

70. **US dollars come from a report first, then a central bank's rate for the day, then the year's average.** This replaces one rough rate a year, some of which were estimates. Each converted round keeps its own rate and names the bank. The check insists on a day's rate when the day is known, and refuses one when it isn't.
71. **Five rounds use the European Central Bank's rate.** The Reserve Bank of New Zealand's file refused an automatic download, and the older Australian file couldn't be read. Of the 42 daily rates that were compared with the European one, 40 were within 1%.
72. **Aether is in the closed or sold group, and shows the word "sold" instead of ×.** Ideally bought it on or before 14 May 2026. Nothing says it closed. A sale can now end a history, but only if it is the first closing step. So Ubco, which went into receivership and was then sold, keeps its × on the day of the receivership.
73. **First AML stays active.** A majority sale was reported on 20 October 2026, from a single source. It is listed as an event, and whether it is complete is under "Still to find".
74. **Crimson's $19m in 2022 is taken as NZ dollars, and its note says so.** The report is from a New Zealand paper and prints only $.
75. **Airwallex's first round is still labelled "Seed", though the company called it a pre-Series A.** It was the first round, and the label decides which gaps are measured. The note gives the company's own name for it.
76. **A round is listed even when only its existence is known.** Marloo's 2024 pre-seed and Ubco's 2016 Series A have no agreed amount. Their amounts are "not disclosed" and their totals say "at least" or carry a warning.
77. **Two Upstream pages are linked through the Internet Archive.** The company's own site no longer opens.
78. **Four releases are linked although their sites block or time out for a script.** The research read them. Three are on Business Wire and one is on Medium. Someone doing the spot-check should open them in a normal browser.
79. **Changes to facts are listed in a data file, not in the test's code.** There are now over 400 lines, and a list of data is easier to read and edit as one.

## Sixteen more ventures

An AI researched 17 more New Zealand ventures on 25 December 2026. Other AI agents then tried to prove each fact wrong and looked for missed rounds. That changed some dates and the currency of three rounds, and no amount or lead investor. None has been checked by a person.

80. **A new group, "Still going, no Series A found".** It says what was found. A company may have raised money that nobody reported, so the site never says one "never raised again".
81. **An amount printed only as "$" is shown, but not converted or added up.** Its currency is "not stated", its dot is hollow, and the page says why. It counts only if some report of the same round says which dollars. For EnergyBank and Cetogenix that is a later report, and their pages say so. Older rounds whose currency was only assumed follow the same rule now (see 106).
82. **The new ventures have their own facts date.** The first 35 were last looked at on 24 December 2026, and nobody looked again for this step. So each new file has its own `facts_as_of`, and the site says which facts have which date.
83. **Parcelport, now Zappy, was left out.** The one page that could be opened names three investors in 2017. It doesn't say whether that was one round, how much it was, or who led.
84. **Cap Table NZ was not used for any new fact.** Its terms restrict republishing.
85. **A raise that was only being sought is an event, not a round.** So is one investor's own announcement, when nothing shows which round it belongs to. Jasper's NZ$2.3m and similar figures are everything raised so far, so they aren't rounds either.

The new ventures changed these results for the ones already here. No amount, date or total of theirs changed.

| Result | Was | Now | Why |
|---|---|---|---|
| Halter, raised a similar amount early on | Ideally, Ivo, Supie | Ideally, Carepatron, Ivo | Carepatron had raised US$5.0m by that point, closer to Halter's US$5.4m |
| Heidi, the same | Partly, Supie, Ideally | Partly, Supie, Carepatron | Carepatron is closer than Ideally |
| Partly, the same | Heidi, Supie, Ideally | Heidi, Supie, Carepatron | Carepatron is closer than Ideally |
| Ideally, the same | Halter, Supie, Ivo | Carepatron, Halter, Supie | Carepatron is the closest |
| Supie, the same | Partly, Heidi, Ideally | Partly, Carepatron, Heidi | Carepatron is closer than Ideally |
| Sunfed, the same | Argo Navis, Winely, Upstream | Scentian Bio, Argo Navis, Winely | Scentian Bio is the closest |
| Argo Navis, the same | Sunfed, Winely, Upstream | Scentian Bio, Sunfed, Winely | Scentian Bio is the closest |
| Middle time, Seed to A | 18 months of 11 | 18 months of 13 | Hnry and Hectre made this step |
| Middle time, Series A to B | 25 months of 14 | 24 months of 15 | Hnry made this step |
| Middle time, Series B to C | 37 months of 9 | 35 months of 10 | Hnry made this step |

## The Payoff page

86. **Payoff is the only page that does maths in the browser.** It runs on what a visitor types, so Python can't work it out beforehand. This is the one exception to decision 13. The sums are in one file, `site/src/payoff.ts`, and `histories/payoff.py` does the same ones. Every build makes a table of cases from the Python version, edge cases included, and the site's tests check the browser against it, down to the words shown.
87. **Payoff names no company, and no venture's page links to it.** A named company beside a return would read as advice. A test checks both. Its starting numbers are examples that belong to no company here.
88. **Payoff gives a sentence, not a number, when the boxes can't work.** For example: a cheque bigger than the valuation, 100% given up, no spending, or an empty box. It also stops at 20 rounds, US$10 trillion and 100 years, because past those the numbers typed are a slip.
89. **What is typed on Payoff stays on the page.** It isn't put in the address, stored or sent anywhere.

## The polish

90. **Each caution is said once on a page, where it matters.** A venture's page says how its facts were gathered beside the facts, so its foot no longer repeats it. The other pages say it at the foot. The rules behind the numbers are on Sources.
91. **A test keeps the words from creeping back.** It counts the sentences we wrote on each kind of page, not names or facts, and fails if a page grows by more than a tenth. If a page needs more words, change the count on purpose.

| Words we wrote | Before | After |
|---|---|---|
| All ventures | 136 | 139 |
| One venture: Halter | 255 | 197 |
| One venture: Hnry | 263 | 190 |
| One venture: Winely | 212 | 163 |
| Compare | 215 | 173 |
| Payoff | 159 | 152 |
| Sources | 383 | 338 |

Seven or more words on each page are the new link for reporting a mistake.

92. **The README is for a stranger.** The steps for changing facts moved to `docs/UPDATING.md`.

## Getting ready to publish

93. **The stored statuses now say what the site shows.** "Liquidated" is now "Entered liquidation", "Wound down" is "Winding down reported" and "Closed" is "Closure reported". The sources show how each of those began. The table that translated them on the way to the screen is gone. This replaces decisions 36 and 37.
94. **Four endings were filled in from the Companies Register.** The receivers' and administrators' own reports say that Opum's, Futureverse's and nanoLayr's assets were sold, and that Ubco's old companies entered liquidation. Each is a new event that a person must check.
95. **Eight rounds no longer rest on Cap Table NZ.** Another public report now backs each of their facts. Exaba's lead investor had no other report, so it is now "not found". Three more rounds still link to Cap Table NZ: Ivo, COUNT and Seascape. They are in the first ten, and changing them before a person checks them would hide a mistake.
96. **Sterling, Drumbeat and Exaba moved by a day or more.** Their old dates came from Cap Table NZ alone. The new ones are from reports that can be opened.
97. **A second ten rounds were drawn, from those added after the first.** The first ten could never have included them. It is a plain random draw, made once. Other rounds were corrected later, but none of these ten (see 100). The same rule applies to each ten.
98. **The link for corrections goes to the public repository's Issues page.** It won't work until that repository exists.
99. **The site points to its sources and no longer says how the facts were gathered.** The owner asked for this. The lines about AI and about checks by a person are gone from every page. A source seen only as a headline still says so. Checks by a person are still recorded and still needed before publishing. This replaces the wording in decision 69.

## Comparing the older facts with the public record

100. **Every round and event of the first 35 ventures was compared again with its sources and other public reports.** No round had a wrong amount in the currency it was raised in. Most of what changed was a missing valuation, a lead that no report supports, or a date. Each change is in `tests/reference/changes.json`, with its old value, new value and reason. The middle times between rounds stayed at 18, 24 and 35 months.
101. **A date is the one in the company's own release, or in a report from its home country.** Some dates had come from American reports printed a day earlier, because of the time difference.
102. **An investor is called the lead only if a report says so.** Being the only investor named, or the platform the money was raised on, isn't leading. Where a sole investor is still shown, a note beside the name says so.
103. **The twenty drawn rounds were not touched,** even where a report disagrees. A person checks them first, so the draw still shows how good the facts were.
104. **Money with no known amount that turned up later is listed as an event, not a round.** COUNT's 2025 pre-seed and Nyriad's later Series B are examples. Every round has to be on one of the two lists the draws were made from, and those can't change.
105. **COUNT no longer has a list of ventures that raised a similar amount.** Its first round has no known amount, so there is no fair way to match it.
106. **Four older rounds are no longer converted.** Advanced Navigation's 2019 round, Ideally's seed, Upstream's 2023 round and nanoLayr's Series A were printed only as "$", and their dollars had been assumed. Ubco's 2017 and 2019 rounds are still converted, because sums in the reports only work in NZ dollars.
107. **The code is under the MIT License, and the facts and wording are under CC BY 4.0.** Anyone can reuse either. The second asks them to credit Venture Histories and say what they changed.
108. **The first person's check found one of the twenty drawn rounds wrong.** Seascape's lead is now Icehouse Ventures, not its chief executive, and the round is dated July 2026, when it was completed. Crimson's 2022 round no longer says its dollars are assumed, because the article shows they are NZ dollars. Nyriad's 2020 round now names Guy Haddleton, whom NZ Herald says led it. No lead had been found before. Each changed round needs a person to confirm it.
109. **"Checked by a person" no longer appears beside a fact.** The owner asked for this. It marked 40 facts and made the other 188 look doubtful, when all of them link to their sources. What was confirmed, and when, is still recorded in `checks/results.json`.

## Filters and currencies

110. **The list has four filters instead of group buttons and an industry dropdown:** where, area, furthest stage, and going or closed. Of the 26 industries, most hold one or two ventures, so `data/areas.json` puts each into one of eight broad areas. A venture's own page still names its industry. This replaces decision 20.
111. **AI is an area of its own, on top of a venture's area.** It needs a source that says the product uses AI, in `ai_source`. Leaving it out means that no such source was found. It doesn't mean there is no AI in the product.
112. **"Moved or based overseas" needs a source too,** in `overseas`. It covers a venture that moved, one that is also based abroad and one that is setting up its headquarters there. Its own page says which. It still counts as a New Zealand or Australian venture.
113. **Furthest stage is the furthest one a round was named after.** A pre-Series A round is not a Series A. A venture with no such name says "No stage named".
114. **Every total also shows the original amounts,** each currency added up on its own. The rate behind each converted round is on the venture's page, under the rounds. Amounts printed only as "$" are still not converted.
115. **The sentence about how the list was picked now counts.** It said "All 7 Australian ones", and would have vanished once one did not fit.
116. **A closing or sale can also be confirmed in a message.** The owner chose this on 29 December 2026, to check sources from a phone. He opens the source and replies with the venture's name. Only then is the check recorded for him, with a note that says it came in a message. An agent's own check never counts.

## Investors

117. **The Investors tab was the owner's choice, on 29 December 2026.** It adds no facts. It lists the leads already stored with each round.
118. **Only a clear, reported lead counts.** A round with no lead is left out, and so is one with a `lead_note`, for the reason in decision 45. The page says how many of each there are. Taking part in a round isn't leading it.
119. **An investor never gets a sum of money.** Reports give the size of a round, not what each investor put in. So an amount is always called the whole round's, and there is no total, average or share.
120. **The page doesn't rate investors.** It has no success rate and no count of closed ventures, because a hand-picked list can't show who invests well. The order is by number of ventures, then rounds, then name.
121. **Two spellings of one investor are joined in `data/investor_names.json`, not in the facts.** A venture's page keeps the words stored with the round, so no confirmation lapses. Airtree and Main Sequence are joined. Nuance Capital with Nuance Connected Capital, and TPK Holdings with Jubilee Glory (TPK), stay apart until the owner decides.
122. **An investor's link is made from its name,** without accents or signs, such as `#/investors/matu-karihi`. The data check fails if two names would get the same link.
123. **The largest dots in an investor's row are drawn first.** Two rounds can be weeks apart, and a large dot would otherwise hide a small one.
124. **The menu's words are smaller on a phone.** Five tabs then fit on one line at 360 px, and `npm run screens` fails if they don't.
