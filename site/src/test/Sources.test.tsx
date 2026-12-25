import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, test } from "vitest";
import { site } from "../data";
import { expectNoAxeProblems, open } from "./helpers";

test("lists every source with its dates and ventures", async () => {
  open("#/sources");
  const rows = document.querySelectorAll("table.sources tbody tr");
  expect(rows).toHaveLength(site.source_counts.all);
  expect(screen.getAllByText("Headline only")).toHaveLength(site.source_counts.headline);
  rows.forEach((row) => {
    expect(row.querySelector('[data-l="Published"]')?.textContent).toBeTruthy();
    expect(row.querySelector('[data-l="Retrieved"]')?.textContent).toMatch(/\d{4}$/);
    expect(row.querySelector('[data-l="Used for"] a')).toBeTruthy();
  });
  await expectNoAxeProblems();
}, 20000);

test("finds a source by publisher, title or venture", async () => {
  open("#/sources");
  await userEvent.type(screen.getByRole("searchbox"), "gazette");
  const found = [...document.querySelectorAll("table.sources tbody tr")];
  expect(found.length).toBeGreaterThan(1);
  found.forEach((row) => expect(row.textContent).toContain("New Zealand Gazette"));
  await userEvent.click(screen.getByRole("button", { name: "Go to venture firms" }));
  expect(document.activeElement?.textContent).toBe("New Zealand venture firms");
});

test("shows everything to keep in mind", () => {
  open("#/sources");
  site.caveats.forEach((c) => expect(screen.getByText(c)).toBeTruthy());
});

test("the counts add up", () => {
  const n = site.source_counts;
  expect(n.read + n.headline + n.vee).toBe(n.all);
});
