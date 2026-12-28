// Opens every kind of screen in a real browser, at phone and desktop width, in light and dark.
// Saves a picture of each, and fails if a page scrolls sideways, logs an error, contacts another
// site, breaks the menu onto a second line, splits its source links into slivers on a phone, prints one chart label over another, or breaks an
// automatic accessibility rule
// (colour contrast and tap size included). It also pictures what a plain page load does not show:
// tables that start closed, and the note that appears over a mark.
//
// Run: npm run screens             (builds nothing: run npm run build first)
//      npm run screens -- <folder> (where the pictures go; the default is site/screens, which git ignores)
import { mkdir, readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright-core";
import { preview } from "vite";

const PAGES = {
  "all-ventures": "#/",
  "all-ventures-table": "#/",
  "venture-halter": "#/venture/halter",
  "venture-winely": "#/venture/winely",
  "venture-opum": "#/venture/opum",
  "venture-ubco": "#/venture/ubco",
  "venture-heidi": "#/venture/heidi",
  "venture-aether": "#/venture/aether",
  "venture-hnry": "#/venture/hnry",
  "venture-wellumio": "#/venture/wellumio",
  "venture-jasper": "#/venture/jasper",
  "compare-two": "#/compare/winely/ubco",
  "compare-three": "#/compare/halter/partly/dawn-aerospace",
  "compare-sold": "#/compare/aether/ideally/partly",
  "compare-table": "#/compare/halter/partly/dawn-aerospace",
  investors: "#/investors",
  "investors-search": "#/investors",
  "investors-none": "#/investors",
  "investor-blackbird": "#/investors/blackbird",
  "investor-tpk-holdings": "#/investors/tpk-holdings",
  "investor-unknown": "#/investors/nobody",
  payoff: "#/payoff",
  "payoff-wrong": "#/payoff",
  sources: "#/sources",
};
const root = fileURLToPath(new URL("..", import.meta.url));
const folder = process.argv[2] ?? `${root}screens`;
await mkdir(folder, { recursive: true });
const axe = await readFile(new URL("../node_modules/axe-core/axe.min.js", import.meta.url), "utf8");

const server = await preview({ root, preview: { port: 8179, strictPort: true, host: "127.0.0.1" }, logLevel: "silent" });
const home = "http://127.0.0.1:8179/";
const browser = await chromium.launch({ channel: "chrome" }).catch(() => chromium.launch({ channel: "msedge" }));
const problems = [];
let pictures = 0;

async function look(theme, size, width, height) {
  const page = await browser.newPage({ viewport: { width, height }, colorScheme: theme, deviceScaleFactor: 1 });
  let name = "";
  page.on("console", (m) => m.type() === "error" && problems.push(`${name}: ${m.text()}`));
  page.on("pageerror", (e) => problems.push(`${name}: ${e.message}`));
  page.on("request", (r) => { if (!/^(data|blob):/.test(r.url()) && !r.url().startsWith(home)) problems.push(`${name}: contacted ${r.url()}`); });
  for (const [title, hash] of Object.entries(PAGES)) {
    name = `${title}-${size}-${theme}`;
    await page.goto("about:blank");
    await page.goto(home + hash);
    await page.evaluate(() => document.fonts.ready);
    if (title === "all-ventures-table") await page.getByRole("button", { name: "Show as a table" }).click();
    if (title === "compare-table") await page.locator("summary").click();
    if (title === "investors-search") await page.getByRole("searchbox").fill("halter");
    if (title === "investors-none") await page.getByRole("searchbox").fill("zzz");
    if (title === "payoff-wrong") { // the boxes a visitor is most likely to get wrong
      await page.getByLabel("Cheque, US$ million").fill("12");
      await page.getByLabel("Net spending a month, US$ thousand").fill("");
    }
    const wide = await page.evaluate(() => document.documentElement.scrollWidth);
    if (wide > width) problems.push(`${name}: scrolls sideways, ${wide} px wide in ${width}`);
    const lines = await page.evaluate(() => new Set([...document.querySelectorAll("nav a")].map((a) => a.offsetTop)).size);
    if (lines > 1) problems.push(`${name}: the menu takes ${lines} lines`);
    const squeezed = await page.evaluate(() => innerWidth <= 760 &&
      [...document.querySelectorAll(":is(.rounds, .led) .src")].some((x) => x.clientWidth < x.closest("tr").clientWidth * 0.9));
    if (squeezed) problems.push(`${name}: source links do not use the full width`);
    const labels = await page.evaluate(() => {
      const texts = [...document.querySelectorAll(".chart text:not(.end)")].map((t) => [t.textContent, t.getBoundingClientRect()]);
      const over = texts.flatMap(([a, p], i) => texts.slice(i + 1).filter(([, q]) =>
        p.left < q.right && q.left < p.right && p.top + 3 < q.bottom - 3 && q.top + 3 < p.bottom - 3).map(([b]) => `${a} is over ${b}`));
      return [...over, ...texts.filter(([, p]) => p.right > innerWidth).map(([a]) => `${a} runs off the screen`)];
    });
    for (const l of labels) problems.push(`${name}: chart label: ${l}`);
    await page.evaluate(axe);
    const found = await page.evaluate(() => window.axe.run({ rules: { "target-size": { enabled: true } } }));
    for (const v of found.violations) problems.push(`${name}: ${v.id}: ${v.nodes[0].target} ${v.nodes[0].failureSummary}`);
    await page.screenshot({ path: `${folder}/${name}.png`, fullPage: true });
    pictures += 1;
  }
  if (size === "desktop") {
    for (const [title, hash, mark] of [["closing-note", "#/", 'a[href="#/venture/opum"] .x'],
      ["led-note", "#/investors", 'a[href="#/investors/movac"] .dt >> nth=-1']]) {
      name = `${title}-desktop-${theme}`;
      await page.goto(home + hash);
      await page.locator(mark).scrollIntoViewIfNeeded();
      await page.locator(mark).hover();
      await page.screenshot({ path: `${folder}/${name}.png` });
      pictures += 1;
    }
  }
  await page.close();
}
// Four pages at once, each with its own size and theme.
await Promise.all(["light", "dark"].flatMap((theme) => [look(theme, "phone", 360, 780), look(theme, "desktop", 1200, 900)]));
await browser.close();
await server.close();
problems.forEach((p) => console.log("PROBLEM", p));
console.log(`Screens: ${pictures} pictures in ${folder}. ${problems.length || "No"} problem${problems.length === 1 ? "" : "s"}.`);
process.exit(problems.length ? 1 : 0);
