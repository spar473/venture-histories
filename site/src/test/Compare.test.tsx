import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, expect, test, vi } from "vitest";
import { ventureById } from "../data";
import { chosen } from "../pages/Compare";
import { expectNoAxeProblems, open } from "./helpers";

afterEach(() => vi.unstubAllGlobals());
const phone = () => vi.stubGlobal("matchMedia", () => ({ matches: true, addEventListener() {}, removeEventListener() {} }));
const names = (ids: string[]) => chosen(ids).map((v) => v.id);

test("always compares two or three different ventures", () => {
  expect(names([])).toEqual(["halter", "partly", "dawn-aerospace"]);
  expect(names(["winely"])).toEqual(["winely", "halter"]);
  expect(names(["halter"])).toEqual(["halter", "partly"]);
  expect(names(["halter", "halter", "ubco"])).toEqual(["halter", "ubco"]);
  expect(names(["a", "ubco", "heidi", "opum", "winely"])).toEqual(["ubco", "heidi", "opum"]);
});

test("a link opens its own comparison, and a pick changes the link", async () => {
  open("#/compare/winely/ubco");
  expect((screen.getByLabelText("Venture 1") as HTMLSelectElement).value).toBe("winely");
  expect((screen.getByLabelText("Venture 3") as HTMLSelectElement).value).toBe("");
  await userEvent.selectOptions(screen.getByLabelText("Venture 3"), "heidi");
  expect(location.hash).toBe("#/compare/winely/ubco/heidi");
  await userEvent.selectOptions(screen.getByLabelText("Venture 3"), "None");
  expect(location.hash).toBe("#/compare/winely/ubco");
});

test("says what a comparison can't show, and leaves out investors who may not have led", () => {
  open("#/compare/airwallex/ubco");
  expect(screen.getByText(/says nothing about how any of them will do/)).toBeTruthy();
  expect(screen.getByText(/Some of Ubco’s early money isn’t known in US dollars, so its line is incomplete/)).toBeTruthy();
  const leads = screen.getByRole("row", { name: /^Investors who led/ });
  expect(leads.textContent).toContain("Lone Pine Capital");
  expect(leads.textContent).not.toContain("ANZi");
  expect(document.title).toBe("Compare Airwallex, Ubco – Venture Histories");
});

test("key facts are the right ones, and the tables carry every running total", () => {
  open("#/compare/halter/ubco");
  const cells = (name: RegExp) => within(screen.getByRole("row", { name })).getAllByRole("cell").map((c) => c.textContent);
  const halter = ventureById("halter")!, ubco = ventureById("ubco")!;
  expect(cells(/^First known round/)).toEqual([`Seed, 26 Oct 2017Not disclosed`, `Angel round, 2015Not disclosed`]);
  expect(cells(/^Latest round/)).toEqual([
    `Series F, 16 Dec 2026NZ$470m, US$255m`, `Series B, 25 Jan 2023NZ$35m, US$20m`]);
  expect(cells(/^Latest known valuation/)).toEqual(["NZ$9.7b, 16 Dec 2026", "NZ$88m, 25 Jan 2023"]);
  expect(cells(/^Total raised/)[0]).toBe("At least about US$656m");
  expect(cells(/^Status/)[1]).toBe(`Receivership, then soldReceivers appointed, 17 Jan 2025`);
  const tables = [...document.querySelectorAll("details table")];
  [halter, ubco].forEach((v, i) => {
    expect([...tables[i]!.querySelectorAll('[data-l="Total so far"]')].map((c) => c.textContent)).toEqual(v.rounds.map((r) => r.running));
  });
});

test("the chart draws one mark for each known round, and none beside the names", () => {
  open("#/compare/halter/partly");
  expect(document.querySelectorAll('.chart rect[fill="var(--c1)"]:not(.under)')).toHaveLength(ventureById("partly")!.rounds.length);
  expect(document.querySelectorAll(".chart .under")).toHaveLength(2);
});

test("a step that has not been taken is not called unknown", () => {
  open("#/compare/halter/partly");
  expect(screen.getByText("No Series C found")).toBeTruthy();
});

test("the same venture can't be picked twice", () => {
  open("#/compare/winely/ubco");
  const second = screen.getByLabelText("Venture 2");
  expect((within(second).getByRole("option", { name: "Winely" }) as HTMLOptionElement).disabled).toBe(true);
  expect((within(second).getByRole("option", { name: "Ubco" }) as HTMLOptionElement).disabled).toBe(false);
});

test("a link naming an unknown venture says so", () => {
  open("#/compare/halter/nobody");
  expect(screen.getByText(/isn’t on this site: nobody/)).toBeTruthy();
});

test("wide screens get one table, phones get one card per venture and one shared chart", () => {
  const wide = open("#/compare/halter/partly/ubco");
  expect(document.querySelectorAll("table.side")).toHaveLength(1);
  wide.unmount();
  phone();
  open("#/compare/halter/partly/ubco");
  expect(document.querySelectorAll("table.side")).toHaveLength(0);
  expect(screen.getAllByRole("article")).toHaveLength(3);
  expect(document.querySelectorAll("svg.chart")).toHaveLength(1);
});

test("a venture with no known amounts is explained, not drawn at the bottom", () => {
  open("#/compare/opum/ubco");
  expect(screen.getByText(/Opum Technologies has no line/)).toBeTruthy();
});

test("has no automatic accessibility problems, wide or on a phone", async () => {
  const wide = open("#/compare/halter/partly/ubco");
  await expectNoAxeProblems();
  wide.unmount();
  phone();
  open("#/compare/halter/partly/ubco");
  await expectNoAxeProblems();
});
