import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, test, vi } from "vitest";
import { site, ventureById } from "../data";
import { changed, everythingChecked, expectNoAxeProblems, goTo, open } from "./helpers";

const rows = () => [...document.querySelectorAll("a.row b")].map((b) => b.textContent);

test("lists every venture, with the facts date and how they were gathered", () => {
  open("#/");
  expect(rows()).toHaveLength(site.ventures.length);
  expect(screen.getAllByText(new RegExp(`Facts as of ${site.facts_as_of}`)).length).toBeGreaterThan(0);
  expect(screen.getByText(/picked by hand/)).toBeTruthy();
  expect(screen.getByText(new RegExp(site.selection))).toBeTruthy();
  expect(site.selection).toContain("can’t show success rates");
});

const pick = (label: string, id: string) => userEvent.selectOptions(screen.getByLabelText(label), id);
const CLOSED = "Closed, sold or in administration";

test("filters work together, and it says when nothing matches", async () => {
  open("#/");
  await pick("Going or closed", CLOSED);
  const closed = site.ventures.filter((v) => v.group === "stopped");
  expect(rows()).toHaveLength(closed.length);
  await pick("Area", "Farming and food");
  const both = closed.filter((v) => v.areas.includes("Farming and food")).map((v) => v.name);
  expect(both).toContain("Sunfed Meats");
  expect(rows()).toEqual(both);
  expect(screen.getByRole("status").textContent).toBe(`Showing ${both.length} of ${site.ventures.length} ventures.`);
  await pick("Where", "overseas");
  expect(rows()).toEqual([]);
  await userEvent.click(screen.getByRole("button", { name: "Clear the filters" }));
  expect(rows()).toHaveLength(site.ventures.length);
  expect(screen.queryByRole("button", { name: "Clear the filters" })).toBeNull();
});

test("every choice leaves as many ventures as it says", async () => {
  open("#/");
  for (const [label, choices] of [["Where", site.filters.where], ["Area", site.filters.area],
    ["Furthest stage", site.filters.stage], ["Going or closed", site.filters.state]] as const) {
    for (const c of choices) {
      await pick(label, c.id);
      expect(rows(), `${label}: ${c.name}`).toHaveLength(c.count);
    }
    await pick(label, "");
  }
});

test("shows the original amounts under the total, and only when they add something", () => {
  open("#/");
  const text = (id: string) => document.querySelector(`a.row[href="#/venture/${id}"] .n`)!.textContent;
  expect(text("halter")).toContain("NZ$760m + US$220m");
  expect(text("airwallex")).toBe(`Total raised: ${ventureById("airwallex")!.total}`);
});

test("searches by investor, whatever the capitals", async () => {
  open("#/");
  await userEvent.type(screen.getByRole("searchbox"), "bessemer");
  expect(rows()).toContain("Halter");
  expect(rows()).toEqual(site.ventures.filter((v) => v.rounds.some((r) => r.lead?.includes("Bessemer"))).map((v) => v.name));
});

test("sorts by most raised, with unknown totals last", async () => {
  open("#/");
  await userEvent.selectOptions(screen.getByLabelText("Sort"), "raised");
  const totals = rows().map((name) => site.ventures.find((v) => v.name === name)!.total_usd_m);
  const known = totals.filter((t) => t !== null);
  expect(known.length).toBeLessThan(totals.length);
  expect(totals).toEqual([...known.toSorted((a, b) => b - a), ...Array(totals.length - known.length).fill(null)]);
});

test("the table alternative carries every round", async () => {
  open("#/");
  await userEvent.click(screen.getByRole("button", { name: "Show as a table" }));
  const halter = screen.getByRole("row", { name: /^Halter/ });
  expect(within(halter).getAllByRole("listitem").map((li) => li.textContent))
    .toEqual(ventureById("halter")!.rounds.map((r) => `${r.label}, ${r.date}: ${r.amount}${r.usd ? ` (${r.usd})` : ""}`));
  expect(halter.textContent).toContain("NZ$8m (about US$5.52m)");
  expect(within(halter).getByText("None found")).toBeTruthy(); // no hint that a live venture may have closed
  const lines = [...document.querySelectorAll("table.all tbody tr")];
  expect(lines).toHaveLength(site.ventures.length);
  for (const row of lines) {
    const v = site.ventures.find((o) => row.querySelector("a")!.getAttribute("href") === `#/venture/${o.id}`)!;
    expect(row.querySelectorAll("li")).toHaveLength(v.rounds.length);
  }
  expect(screen.getByRole("row", { name: /^Ubco/ }).textContent).toContain("Series B first money, 23 Sep 2021: US$10m (not added)");
  const opum = screen.getByRole("row", { name: /^Opum/ });
  expect(opum.textContent).toContain(`Receivers appointed, 25 Jul 2023`);
  await expectNoAxeProblems();
});

test("keeps the filters after opening a venture and coming back", async () => {
  open("#/");
  await pick("Going or closed", CLOSED);
  await goTo("#/venture/winely");
  await goTo("#/");
  expect(rows()).toHaveLength(site.ventures.filter((v) => v.group === "stopped").length);
});

test("no page says that a person checked a fact, even once every fact is", async () => {
  await changed("ubco", everythingChecked, async () => {
    const list = open("#/");
    await userEvent.click(screen.getByRole("button", { name: "Show as a table" }));
    expect(screen.getByRole("row", { name: /^Ubco/ }).textContent).toContain("Receivers appointed");
    expect(document.body.textContent).not.toMatch(/checked by/i);
    list.unmount();
    open("#/venture/ubco");
    for (const hash of ["#/venture/ubco", "#/compare/ubco/halter"]) {
      await goTo(hash);
      expect(document.querySelectorAll("details tbody tr").length).toBeGreaterThan(0);
      expect(document.body.textContent).not.toMatch(/checked by/i);
    }
  });
});

test("draws each round and each closing where Python put it", () => {
  open("#/");
  const opum = document.querySelector('a.row[href="#/venture/opum"]')!;
  expect(opum.querySelectorAll(".dt.u")).toHaveLength(2); // both amounts undisclosed, so both hollow
  expect(opum.querySelector(".x")?.getAttribute("data-tip")).toBe("Receivers appointed, 25 Jul 2023.");
  expect(opum.textContent).toContain("Total raised: Not known");
  const halter = document.querySelector('a.row[href="#/venture/halter"]')!;
  expect(halter.querySelector(".x")).toBeNull();
  const v = ventureById("halter")!;
  expect(halter.textContent).toContain(`Total raised: ${v.total}`);
  expect([...halter.querySelectorAll<HTMLElement>(".dt")].map((d) => d.style.left)).toEqual(v.rounds.map((r) => `${r.x}%`));
});

test("Back returns to the same place in the list, and a link opens at the top", async () => {
  open("#/");
  const scrollTo = vi.mocked(window.scrollTo);
  Object.defineProperty(window, "scrollY", { value: 900, configurable: true });
  dispatchEvent(new Event("scroll"));
  await userEvent.click(document.querySelector('a.row[href="#/venture/winely"]')!);
  await goTo("#/venture/winely");
  expect(scrollTo).toHaveBeenLastCalledWith(0, 0);
  await goTo("#/"); // no link was clicked, so this is Back
  expect(scrollTo).toHaveBeenLastCalledWith(0, 900);
  expect(document.activeElement?.getAttribute("href")).toBe("#/venture/winely");
  // A link to the page already open changes nothing, and must not be remembered.
  await goTo("#/compare/halter/partly");
  await userEvent.click(screen.getByRole("link", { name: "Compare" }));
  await goTo("#/compare");
  await goTo("#/");
  expect(scrollTo).toHaveBeenLastCalledWith(0, 900);
  await userEvent.click(screen.getByRole("link", { name: "Sources" }));
  await goTo("#/sources");
  await userEvent.click(screen.getByRole("link", { name: "All ventures" }));
  await goTo("#/");
  expect(scrollTo).toHaveBeenLastCalledWith(0, 0);
});

test("has no automatic accessibility problems", async () => {
  open("#/");
  await expectNoAxeProblems();
});
