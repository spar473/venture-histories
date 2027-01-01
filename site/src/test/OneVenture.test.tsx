import { screen, within } from "@testing-library/react";
import { expect, test } from "vitest";
import { site, ventureById } from "../data";
import { chartShape, knownRounds, placeLabels } from "../parts/chartShape";
import { expectNoAxeProblems, goTo, open } from "./helpers";

test("every round and event links its sources", async () => {
  open("#/");
  for (const v of site.ventures) {
    await goTo(`#/venture/${v.id}`);
    expect(document.title).toContain(v.name);
    const each = [...document.querySelectorAll(".rounds tbody tr, .events > li")];
    expect(each).toHaveLength(v.rounds.length + v.events.length);
    [...v.rounds.toReversed(), ...v.events].forEach((f, i) => {
      expect(each[i]!.querySelectorAll(".src a")).toHaveLength(f.sources.length);
    });
    expect(screen.getByText(/description have no report of their own/)).toBeTruthy();
  }
}, 30000);

test("shows industry beside each look-alike and says industry was not used", async () => {
  open("#/");
  const shown = site.ventures.filter((v) => v.look_alikes);
  expect(shown.length).toBeGreaterThan(0);
  for (const v of shown) {
    await goTo(`#/venture/${v.id}`);
    expect(screen.getByText(/Size only, not industry/)).toBeTruthy();
    expect(screen.getByText("This says nothing about how any of them will do.")).toBeTruthy();
    const each = [...document.querySelectorAll<HTMLElement>(".sim > li")];
    expect(each).toHaveLength(v.look_alikes!.ventures.length);
    v.look_alikes!.ventures.forEach((s, i) => {
      expect(within(each[i]!).getByRole("link", { name: s.name }).getAttribute("href")).toBe(`#/venture/${s.id}`);
      expect(within(each[i]!).getByText(`${s.industry}. ${s.outcome}.`)).toBeTruthy();
    });
  }
  // One that ended says how, beside its industry.
  expect(shown.some((v) => v.look_alikes!.ventures.some((s) => s.stopped && !s.outcome.startsWith("Latest")))).toBe(true);
}, 30000);

test("every note, disagreement, gap and founding source is on its venture's page", async () => {
  open("#/");
  for (const v of site.ventures) {
    await goTo(`#/venture/${v.id}`);
    const page = document.querySelector("main")!.textContent!;
    for (const text of [...v.rounds.map((r) => r.note), ...v.conflicts, ...v.unknown, ...v.events.map((e) => e.text)]) {
      if (text) expect(page).toContain(text);
    }
    expect(page).toContain(v.founded ? `Founded ${v.founded}` : "Founding year not found");
    expect(document.querySelectorAll(".trust .src a")).toHaveLength(
      (v.founded ? v.founded_sources.length : 0) + (v.ai_source ? 1 : 0) + (v.overseas ? 1 : 0));
    if (v.overseas) expect(page).toContain(v.overseas.text);
    expect(page.toLowerCase()).not.toMatch(/money is missing|missing early/); // could be read as money gone astray
  }
});

test("shows the rate behind every amount reported in another currency", async () => {
  open("#/");
  for (const v of site.ventures) {
    await goTo(`#/venture/${v.id}`);
    const lines = [...document.querySelectorAll("table.rates tbody tr")].map((r) => [...r.querySelectorAll("td")].map((d) => d.textContent));
    expect(lines).toEqual(v.rounds.filter((r) => r.rate).toReversed().map((r) => [r.amount, r.usd, r.rate]));
  }
}, 30000);

test("a line runs along to each round, then up, and ends with the venture's history", () => {
  const v = ventureById("winely")!, p = ventureById("partly")!;
  const s = chartShape([p, v], 1120, false);
  const known = knownRounds(p);
  expect(s.corners(p)).toEqual([
    ...known.flatMap((r, i) => [...(i ? [{ x: s.x(r.months), y: s.y(known[i - 1]!.running_usd_m) }] : []), { x: s.x(r.months), y: s.y(r.running_usd_m) }]),
    { x: s.x(p.months), y: s.y(p.total_usd_m!) }]);
  expect(s.corners(v).at(-1)!.x).toBe(s.x(v.months)); // a closed one stops where it closed
  expect(s.x(12) - s.x(0)).toBeCloseTo((s.right - s.left) / (Math.max(p.months, v.months) / 12), 6);
  expect(s.x(0)).toBe(s.left);
});

test("every page points to the sources once, and never says how the facts were gathered", async () => {
  open("#/");
  for (const hash of ["#/", "#/venture/ubco", "#/venture/halter", "#/compare/halter/ubco", "#/sources"]) {
    await goTo(hash);
    const venture = hash.startsWith("#/venture");
    const said = venture ? "Each round and event has its sources linked beside it." : site.sourced;
    expect(document.querySelector(venture || hash === "#/sources" ? "main" : "footer")!.textContent).toContain(said);
    expect(document.body.textContent!.split(said).length).toBe(2); // said once
    expect(document.body.textContent).not.toMatch(/An AI gathered|yet to compare|checked by a person|From earlier evidence/i);
  }
  expect(site.sourced).toMatch(/^All \d+ rounds and events link to the public reports behind them\.$/);
});

test("an amount that was not disclosed is drawn hollow", () => {
  open("#/venture/dawn-aerospace");
  const marks = [...document.querySelectorAll(".chart circle:not([fill=transparent])")];
  expect(marks.map((m) => m.getAttribute("fill") === "var(--bg)")).toEqual(ventureById("dawn-aerospace")!.rounds.map((r) => !r.disclosed));
});

test("one venture's figures, lead, valuation and source warnings, as a reader sees them", async () => {
  open("#/venture/halter");
  const figures = [...document.querySelectorAll(".kf > div")].map((d) => d.textContent);
  expect(figures).toEqual(["Total raisedAt least about US$656mAs reported: NZ$760m + US$220m", "Latest roundSeries FNZ$470m, 16 Dec 2026",
    "Latest known valuationNZ$9.7b16 Dec 2026", `Since first known round${ventureById("halter")!.followed}`]);
  expect(document.querySelectorAll(".chart [data-tip]")).toHaveLength(6); // the undisclosed seed has no known total yet
  await goTo("#/venture/ubco");
  expect(document.querySelector(".kf")?.textContent).toContain("About US$36.2mAs reported: NZ$44.5m + US$10m. May count US$10m twice. See the June 2021 round.");
  expect(document.querySelector(".kf")?.textContent).toContain("First known round to receivershipRoughly 9.5 yearsReceivers appointed, 17 Jan 2025");
  expect(document.querySelector(".chart .end")?.getAttribute("data-tip")).toContain("Receivers appointed, 17 Jan 2025");
  await goTo("#/venture/advanced-navigation");
  expect(screen.getAllByText(/Headline only/).length).toBeGreaterThan(0);
  await goTo("#/venture/airwallex");
  expect(screen.getByText("ANZi Ventures and Salesforce Ventures (co-leads in one report, no lead named in the release)")).toBeTruthy();
});

test("a sold venture says sold, not ×, which means closed", async () => {
  open("#/venture/aether");
  expect(document.querySelector(".chart .end")).toBeNull();
  expect(document.querySelector(".chart .nm")?.textContent).toBe("Aether, sold");
  expect(document.querySelector(".chart .nm")?.getAttribute("data-tip")).toBe("Aether. Sale to Ideally reported, 14 May 2026.");
  expect(document.querySelector(".kf")?.textContent).toContain("First known round to reported sale9 months");
  await goTo("#/venture/ubco"); // sold too, but only after receivers were appointed
  expect(document.querySelector(".chart .end")?.textContent).toBe("×");
  await goTo("#/");
  expect(document.querySelector('a[href="#/venture/aether"] .x')?.textContent).toBe("sold");
  expect(document.querySelector('a[href="#/venture/ubco"] .x')?.textContent).toBe("×");
});

test("bars are as long as the months they stand for", () => {
  open("#/venture/halter");
  const bars = [...document.querySelectorAll<HTMLElement>(".bar-box .b:not(.g)")].map((b) => parseFloat(b.style.width));
  const months = site.steps.map((s) => ventureById("halter")!.gaps[s.name]!.months!);
  expect(bars[1]).toBeCloseTo((months[1]! / 60) * 100, 2); // the full width is 60 months, unless a venture took longer
  bars.forEach((b, i) => expect(b / bars[0]!).toBeCloseTo(months[i]! / months[0]!, 3)); // the browser keeps four decimals
  const first = site.steps[0]!;
  expect(screen.getByText(`Middle of ${first.ventures}: ${first.middle_months} mo`)).toBeTruthy();
});

test("Opum has no line, no zero, and a reason", () => {
  open("#/venture/opum");
  expect(document.querySelector(".chart")).toBeNull();
  expect(screen.getByText(/has no line, because the amounts/)).toBeTruthy();
  expect(screen.getAllByText("Not known").length).toBeGreaterThan(1);
  expect(document.body.textContent).not.toMatch(/\$0\b/);
});

test("says when larger ventures go off the top, and only then", async () => {
  open("#/venture/winely");
  expect(screen.getByText(/go off the top/)).toBeTruthy();
  await goTo("#/venture/airwallex");
  expect(screen.queryByText(/go off the top/)).toBeNull();
});

test("grey lines are cut off at the edge of the chart", () => {
  open("#/venture/winely");
  const others = document.querySelector(".others")!;
  expect(others.getAttribute("clip-path")).toMatch(/^url\(#/);
  const s = chartShape([ventureById("winely")!], 640, false);
  expect(s.y(1000)).toBeLessThan(s.top); // off the top, not squashed against it
});

test("a round that is part of another round says it was not added", () => {
  open("#/venture/ubco");
  expect(screen.getByText("Not added to the total")).toBeTruthy();
});

test("in every set of three, names keep clear of each other, of other lines and of the ends of other lines", () => {
  const crosses = (line: { x: number; y: number }[], left: number, right: number, y: number) => line.slice(1).some((b, i) => {
    const a = line[i]!; // each part of a line runs either along or up
    return b.x > left && a.x < right && Math.max(a.y, b.y) > y - 8 && Math.min(a.y, b.y) < y + 10;
  });
  const known = site.ventures.filter((v) => v.total_usd_m !== null);
  const wrong: string[] = [];
  let sets = 0;
  for (const [width, narrow] of [[320, true], [1120, false]] as const) {
    known.forEach((a, i) => known.slice(i + 1).forEach((b, j) => known.slice(i + j + 2).forEach((c) => {
      sets += 1;
      const s = chartShape([a, b, c], width, narrow);
      const ends = [a, b, c].map((v) => ({ x: s.x(v.months), y: s.y(v.total_usd_m!), line: s.corners(v), name: narrow ? v.phone_name : v.short_name }));
      const boxes = placeLabels(ends, s.foot, s.right).map((p, n) => ({ y: p.y, left: p.x + 11, right: p.x + 11 + ends[n]!.name.length * 7 }));
      boxes.forEach((m, n) => {
        if (m.y > s.foot || m.y < 8) wrong.push(`${ends[n]!.name} is outside the chart`);
        const gap = (e: { x: number; y: number }) => Math.hypot(m.left - 11 - e.x, m.y - e.y);
        ends.forEach((e, o) => o !== n && gap(e) < 18 && gap(e) < gap(ends[n]!) && wrong.push(`${ends[n]!.name} sits at the end of ${e.name}'s line`));
        ends.forEach((e, o) => o !== n && crosses(e.line, m.left, m.right, m.y) && wrong.push(`${ends[n]!.name} is on ${e.name}'s line`));
        boxes.slice(n + 1).forEach((o) => Math.abs(m.y - o.y) < 16 && m.left < o.right && o.left < m.right && wrong.push("two names overlap"));
      });
    })));
  }
  expect(sets).toBe(known.length * (known.length - 1) * (known.length - 2) / 3);
  expect(wrong).toEqual([]);
});

test("an unknown venture is a missing page", () => {
  open("#/venture/nobody");
  expect(screen.getByRole("heading", { name: "Page not found" })).toBeTruthy();
});

test("moving to a new page puts the focus on its heading", async () => {
  open("#/");
  await goTo("#/venture/ubco");
  expect(document.activeElement).toBe(screen.getByRole("heading", { level: 1 }));
});

test("has no automatic accessibility problems", async () => {
  open("#/venture/ubco");
  await expectNoAxeProblems();
});
