import { expect, test } from "vitest";
import { site } from "../data";
import { open } from "./helpers";

/** Words in the sentences we wrote on each page, counted after the trim of 25 December 2026. A page may grow by a tenth. */
const TRIMMED = { "#/": 139, "#/venture/halter": 197, "#/venture/hnry": 190, "#/venture/winely": 163, "#/compare": 173, "#/investors": 97, "#/investors/blackbird": 73, "#/payoff": 152, "#/sources": 338 };

/** Every paragraph, chart key and caution. Leaves out tables, names, and lines that only state a venture's own facts. */
function words() {
  const facts = (text: string) => site.ventures.some((v) =>
    text === v.what || text.startsWith(`${v.industry}. ${v.place}.`) || text.startsWith(`Compare ${v.name} `));
  return [...document.querySelectorAll("p:not(.key), .key span, footer .w, li")]
    .filter((el) => (el.tagName !== "LI" || site.caveats.includes(el.textContent!)) && !el.closest("table") && !facts(el.textContent!))
    .flatMap((el) => el.textContent!.split(/\s+/).filter((w) => /\w/.test(w)));
}

test.each(Object.entries(TRIMMED))("the words on %s have not crept back", (hash, trimmed) => {
  open(hash);
  const n = words().length;
  expect(n, `${n} words`).toBeLessThanOrEqual(trimmed * 1.1);
  expect(n, `${n} words: the count here is out of date`).toBeGreaterThan(trimmed * 0.8);
});
