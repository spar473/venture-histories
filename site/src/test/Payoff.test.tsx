import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, test } from "vitest";
import { site } from "../data";
import cases from "../generated/payoff-cases.json";
import { PROBLEMS } from "../pages/Payoff";
import { deal, inMillions, inMonths, inPercent, runway } from "../payoff";
import { read } from "../plain";
import { expectNoAxeProblems, goTo, open } from "./helpers";

const deals = cases.deals.map((c) => [JSON.stringify(c.typed), c] as const);
const runways = cases.runways.map((c) => [JSON.stringify(c.typed), c] as const);

test.each(deals)("the browser agrees with Python on the deal %s", (_, { typed, answer, words }) => {
  const ours = deal(typed);
  if ("problem" in ours || "problem" in answer) {
    expect(ours).toEqual(answer);
    return;
  }
  for (const key of ["start", "end", "sale", "money_back"] as const) {
    expect(ours[key] / (answer as typeof ours)[key]).toBeCloseTo(1, 10);
  }
  expect({ start: inPercent(ours.start), end: inPercent(ours.end), sale: inMillions(ours.sale), money_back: inMillions(ours.money_back) }).toEqual(words);
});

test.each(runways)("the browser agrees with Python on how long the money lasts: %s", (_, { typed, answer, words }) => {
  const ours = runway(typed);
  if ("problem" in ours || "problem" in answer) {
    expect(ours).toEqual(answer);
    return;
  }
  expect(ours.months / (answer as typeof ours).months).toBeCloseTo(1, 10);
  expect(inMonths(ours.months)).toBe(words);
});

const box = (name: RegExp) => screen.getByLabelText(name);
const type = async (name: RegExp, text: string) => {
  await userEvent.clear(box(name));
  if (text) await userEvent.type(box(name), text);
};
const answer = (name: string) => screen.getByRole("group", { name }).textContent!;

test("the worked example, as a visitor sees it", async () => {
  open("#/payoff");
  expect(screen.getByRole("heading", { level: 1 }).textContent).toBe("What would have to be true?");
  expect(screen.getByRole("link", { name: "Payoff" }).getAttribute("aria-current")).toBe("page");
  expect(document.title).toBe("Payoff – Venture Histories");
  const said = answer("It must sell for about");
  for (const part of ["US$195.3m", "start with 2.5%", "end with 1.28%", "a sale of US$19.5m"]) expect(said).toContain(part);
  expect(said).toContain("leaves out payout preferences, fees, tax and new shares for staff");
  await type(/^Later rounds/, "0");
  expect(answer("It must sell for about")).toContain("US$100m");
  expect(answer("It runs out in about")).toContain("25 months");
});

test("the middle time comes from the site's own data, with its warning", () => {
  open("#/payoff");
  const step = site.steps.find((s) => s.name === "Seed to A")!;
  const said = answer("It runs out in about");
  expect(said).toContain(`${step.middle_months} months, across ${step.ventures} ventures`);
  expect(said).toContain("Ventures that never raised again aren’t counted");
});

test.each([
  [/^Cheque/, "11", "It must sell for about", /bigger than the whole company/],
  [/^Cheque/, "", "It must sell for about", /Type the cheque/],
  [/^Cheque/, "ten", "It must sell for about", /Type the cheque/],
  [/^Share given up/, "100", "It must sell for about", /leaves you with nothing/],
  [/^Later rounds/, "2.5", "It must sell for about", /whole number/],
  [/^Net spending/, "0", "It runs out in about", /doesn’t run out/],
  [/^Money raised/, "", "It runs out in about", /Type the money raised/],
])("numbers that can't work get plain words and no answer: %s %s", async (name, text, title, words) => {
  open("#/payoff");
  await type(name, text);
  expect(answer(title)).toMatch(words);
  expect(answer(title)).not.toMatch(/NaN|Infinity|undefined/);
  expect(document.querySelectorAll(".big")).toHaveLength(1); // only the other sum still has one
  expect(box(name).getAttribute("aria-invalid")).toBe("true");
});

test("every problem has its own words", () => {
  const problems = [...cases.deals, ...cases.runways].flatMap(({ answer: a }) => ("problem" in a ? [a.problem] : []));
  expect(new Set(problems)).toEqual(new Set(Object.keys(PROBLEMS)));
});

test("numbers are read the way people type them", () => {
  expect(["0.25", " 1,000 ", "US$2.5", "$3", "20%", ".5", "-1", "1,000,000.5"].map(read)).toEqual([0.25, 1000, 2.5, 3, 20, 0.5, -1, 1000000.5]);
  expect(["", " ", "ten", "1e9", "0,25", "1.2.3", "5m"].map(read)).toEqual(Array(7).fill(null));
});

test("no company is named, and no venture's page leads here", async () => {
  open("#/payoff");
  const page = document.querySelector("main")!;
  const words = ` ${page.textContent!.toLowerCase()} `;
  for (const v of site.ventures) expect(words).not.toMatch(new RegExp(`\\b${v.name.toLowerCase().replace(/[^a-z0-9 ]/g, ".")}\\b`));
  expect(within(page).queryAllByRole("link")).toEqual([]);
  for (const v of site.ventures) {
    await goTo(`#/venture/${v.id}`);
    expect(document.querySelector('main a[href*="payoff"]')).toBeNull();
  }
}, 20000);

test("has no automatic accessibility problems, right or wrong", async () => {
  open("#/payoff");
  await expectNoAxeProblems();
  await type(/^Cheque/, "11");
  await expectNoAxeProblems();
});
