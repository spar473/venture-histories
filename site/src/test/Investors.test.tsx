import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, test, vi } from "vitest";
import { investorById, pointedTo, site, ventureById } from "../data";
import { expectNoAxeProblems, goTo, open } from "./helpers";

const several = () => [...document.querySelectorAll<HTMLAnchorElement>("a.row")];
const once = () => [...document.querySelectorAll<HTMLElement>(".once li")];
const names = () => [...several(), ...once()].map((el) => el.querySelector("b")!.textContent);
const search = (text: string) => userEvent.type(screen.getByRole("searchbox"), text);

test("lists every investor once, split by whether it led in more than one venture", () => {
  open("#/investors");
  expect(names()).toEqual(site.investors.map((i) => i.name));
  expect(several().map((a) => a.getAttribute("href"))).toEqual(
    site.investors.filter((i) => i.ventures > 1).map((i) => `#/investors/${i.id}`));
  expect(several()[0]!.textContent).toContain(`${site.investors[0]!.ventures_text}, ${site.investors[0]!.rounds_text}`);
  expect(document.title).toBe("Investors – Venture Histories");
  expect(screen.getByText(site.who_led)).toBeTruthy();
  expect(screen.getByText(/picked by hand, so this can’t show who invests well/)).toBeTruthy();
});

test("draws a dot for each round led, where Python put it, with the whole round in its note", () => {
  open("#/investors");
  for (const row of several()) {
    const investor = site.investors.find((i) => row.getAttribute("href") === `#/investors/${i.id}`)!;
    const dots = [...row.querySelectorAll<HTMLElement>(".dt")];
    const drawn = dots.map((d) => `${d.dataset.tip} ${d.style.left} ${d.style.width} ${d.classList.contains("u")}`);
    expect(drawn.toSorted()).toEqual(investor.rounds.map((r) => {
      const { round } = pointedTo(r);
      return `${r.tip} ${round.x}% ${round.dot}px ${!round.disclosed}`;
    }).toSorted());
    const sizes = dots.map((d) => parseFloat(d.style.width));
    expect(sizes).toEqual(sizes.toSorted((a, b) => b - a)); // small ones go on top, so none is hidden
    for (const d of dots) expect(d.dataset.tip).toContain("Whole round: ");
  }
  expect(document.querySelector(".key")!.textContent).toContain("more money in the whole round");
});

test("an investor in one venture shows that venture and every round it led there", () => {
  open("#/investors");
  const single = site.investors.filter((i) => i.ventures === 1);
  expect(once()).toHaveLength(single.length);
  single.forEach((i, n) => {
    const [investor, venture] = [...once()[n]!.querySelectorAll("a")];
    expect(investor!.getAttribute("href")).toBe(`#/investors/${i.id}`);
    expect(venture!.getAttribute("href")).toBe(`#/venture/${i.rounds[0]!.venture}`);
    const rounds = i.rounds.map((r) => pointedTo(r).round).map((r) => `${r.label}, ${r.date}`).join("; ");
    expect(once()[n]!.textContent).toBe(`${i.name}${ventureById(i.rounds[0]!.venture)!.name}: ${rounds}`);
  });
});

test("search finds an investor or a venture, whatever the accents, and says when nothing matches", async () => {
  open("#/investors");
  await search("matu k");
  expect(names()).toContain("Matū Karihi");
  await userEvent.clear(screen.getByRole("searchbox"));
  await search("HALTER");
  const ledHalter = site.investors.filter((i) => i.rounds.some((r) => r.venture === "halter")).map((i) => i.name);
  expect(ledHalter.length).toBeGreaterThan(1);
  expect(names()).toEqual(ledHalter);
  expect(screen.getByRole("status").textContent).toBe(`Showing ${ledHalter.length} of ${site.investors.length} investors.`);
  await search(" zzz");
  expect(names()).toEqual([]);
  expect(screen.queryByRole("heading", { level: 2 })).toBeNull();
  expect(screen.getByText(/No investor matches/)).toBeTruthy();
  await expectNoAxeProblems();
  await userEvent.click(screen.getByRole("button", { name: "Clear the search" }));
  expect(names()).toHaveLength(site.investors.length);
});

test("one investor's page has every round it led, newest first, with who else led and the sources", async () => {
  open("#/investors");
  for (const i of site.investors) {
    await goTo(`#/investors/${i.id}`);
    expect(document.title).toBe(`${i.name} – Venture Histories`);
    expect(screen.getByRole("heading", { level: 1 }).textContent).toBe(i.name);
    expect(screen.getByText(`${i.ventures_text}, ${i.rounds_text}`)).toBeTruthy();
    expect(screen.getByText(/The amount is the whole round’s, not what this investor put in/)).toBeTruthy();
    const lines = [...document.querySelectorAll(".led tbody tr")];
    expect(lines).toHaveLength(i.rounds.length);
    i.rounds.toReversed().forEach((r, n) => {
      const { venture, round } = pointedTo(r);
      const cells = [...lines[n]!.children];
      expect(cells[0]!.querySelector("a")!.getAttribute("href")).toBe(`#/venture/${venture.id}`);
      expect(cells.slice(0, 5).map((c) => c.textContent)).toEqual([venture.name, round.label, round.date,
        `${round.amount}${round.usd ?? ""}`, r.also.map((o) => o.name).join(", ") || "None reported"]);
      expect([...cells[4]!.querySelectorAll("a")].map((a) => a.getAttribute("href"))).toEqual(r.also.map((o) => `#/investors/${o.id}`));
      expect(cells[3]!.getAttribute("data-l")).toBe("Whole round"); // the only label beside it on a phone
      expect(cells[5]!.querySelectorAll("a")).toHaveLength(round.sources.length);
    });
  }
  expect(screen.getByRole("columnheader", { name: "Whole round" })).toBeTruthy();
  expect(screen.getByText(/only rounds this site knows about, and only ones this investor was reported to have led/)).toBeTruthy();
}, 30000);

test("a venture's page links each name under Led by, in its own words, and leaves a doubtful lead as text", async () => {
  open("#/venture/airwallex");
  const cells = [...document.querySelectorAll('.rounds td[data-l="Led by"]')];
  ventureById("airwallex")!.rounds.toReversed().forEach((r, n) => {
    expect(cells[n]!.textContent).toBe(r.lead ?? "Not found");
    expect([...cells[n]!.querySelectorAll("a")].map((a) => a.textContent)).toEqual(r.lead_parts.filter((p) => p.investor).map((p) => p.text));
  });
  const joint = cells.find((c) => c.textContent === "Tencent and Sequoia China")!;
  expect([...joint.querySelectorAll("a")].map((a) => a.getAttribute("href"))).toEqual(["#/investors/tencent", "#/investors/sequoia-china"]);
  expect(cells.find((c) => c.textContent!.startsWith("ANZi"))!.querySelector("a")).toBeNull();
  for (const v of site.ventures) {
    for (const p of v.rounds.flatMap((r) => r.lead_parts)) {
      if (p.investor !== null) expect(investorById(p.investor), `${v.name}: ${p.text}`).toBeTruthy();
    }
  }
});

test("Back returns to the same place, with the search still there", async () => {
  open("#/investors");
  await search("halter");
  const scrollTo = vi.mocked(window.scrollTo);
  Object.defineProperty(window, "scrollY", { value: 700, configurable: true });
  dispatchEvent(new Event("scroll"));
  await userEvent.click(document.querySelector('a.row[href="#/investors/blackbird"]')!);
  await goTo("#/investors/blackbird");
  expect(scrollTo).toHaveBeenLastCalledWith(0, 0);
  expect(document.activeElement).toBe(screen.getByRole("heading", { level: 1 }));
  Object.defineProperty(window, "scrollY", { value: 300, configurable: true });
  dispatchEvent(new Event("scroll"));
  const halters = () => [...document.querySelectorAll<HTMLElement>('.led a[href="#/venture/halter"]')];
  expect(halters().length).toBeGreaterThan(1);
  await userEvent.click(halters()[1]!);
  await goTo("#/venture/halter");
  expect(scrollTo).toHaveBeenLastCalledWith(0, 0);
  await goTo("#/investors/blackbird"); // no link was clicked, so this is Back
  expect(scrollTo).toHaveBeenLastCalledWith(0, 300);
  expect(document.activeElement).toBe(halters()[1]); // the one that was followed, not the first to the same page
  await goTo("#/investors");
  expect(scrollTo).toHaveBeenLastCalledWith(0, 700);
  expect(document.activeElement?.getAttribute("href")).toBe("#/investors/blackbird");
  expect(screen.getByRole<HTMLInputElement>("searchbox").value).toBe("halter");
});

test("an unknown investor is a missing page", () => {
  open("#/investors/nobody");
  expect(screen.getByRole("heading", { name: "Page not found" })).toBeTruthy();
  expect(document.title).toBe("Page not found – Venture Histories");
});

test("the menu marks the tab, on the list and on an investor's page", async () => {
  open("#/investors");
  const menu = within(screen.getByRole("navigation"));
  expect(menu.getAllByRole("link").map((a) => a.textContent)).toEqual(["All ventures", "Compare", "Investors", "Payoff", "Sources"]);
  expect(menu.getByRole("link", { name: "Investors" }).getAttribute("aria-current")).toBe("page");
  await goTo("#/investors/blackbird");
  expect(menu.getByRole("link", { name: "Investors" }).getAttribute("aria-current")).toBe("true");
});

test("has no automatic accessibility problems", async () => {
  open("#/investors");
  await expectNoAxeProblems();
  await goTo("#/investors/blackbird");
  await expectNoAxeProblems();
});
