import type { Round, Venture } from "../types";

// Where things go in the money chart. Drawing only: every amount and month comes from Python.
export const HEIGHT = 340;
const TOP = 14;
const BOTTOM = 34;
const LOWEST = 0.5; // US$m at the foot of the chart
const LABEL_GAP = 18;
const BESIDE = 24; // a name this close to the end of a line reads as that line's name
const LETTER = 7.4; // about the width of one letter of a name, in pixels

export interface Point { x: number; y: number }
export interface End extends Point { name: string; line: Point[] }
export type Shape = ReturnType<typeof chartShape>;
export type KnownRound = Round & { running_usd_m: number };

export const knownRounds = (v: Venture): KnownRound[] => v.rounds.filter((r): r is KnownRound => r.running_usd_m !== null);

export function chartShape(ventures: Venture[], width: number, narrow: boolean) {
  const left = 74;
  const right = width - (narrow ? 96 : 138);
  const foot = HEIGHT - BOTTOM;
  const years = Math.max(24, ...ventures.map((v) => v.months)) / 12;
  const highest = Math.max(20, ...ventures.map((v) => v.total_usd_m ?? 0)) * 1.5;
  const x = (months: number) => left + (months / 12 / years) * (right - left);
  const y = (usd: number) => foot - (Math.log(Math.max(usd, LOWEST) / LOWEST) / Math.log(highest / LOWEST)) * (foot - TOP);
  const step = years > 8 ? 2 : 1;
  const yearMarks = Array.from({ length: Math.floor(years / step) + 1 }, (_, i) => i * step);
  /** The corners of a venture's line: along to each round, then up to its new total. */
  const corners = (v: Venture): Point[] => {
    const known = knownRounds(v);
    const last = known.at(-1);
    if (!last) return [];
    const steps = known.flatMap((r, i) => {
      const at = { x: x(r.months), y: y(r.running_usd_m) };
      const before = known[i - 1];
      return before ? [{ x: at.x, y: y(before.running_usd_m) }, at] : [at];
    });
    return [...steps, { x: x(v.months), y: y(last.running_usd_m) }];
  };
  const line = (v: Venture) => corners(v).map((p, i) => `${i ? "L" : "M"}${p.x} ${p.y}`).join("");
  return {
    left, right, top: TOP, foot, x, y, corners, line, yearMarks,
    moneyMarks: [1, 10, 100, 1000].filter((m) => m <= highest),
    goesOffTheTop: (v: Venture) => knownRounds(v).some((r) => r.running_usd_m > highest && r.months / 12 <= years),
  };
}

/** Whether a line crosses the box a name would fill. Lines only run along and up. */
function crosses(line: Point[], left: number, right: number, middle: number) {
  return line.slice(1).some((b, i) => {
    const a = line[i]!;
    return Math.max(a.x, b.x) > left && Math.min(a.x, b.x) < right
      && Math.max(a.y, b.y) > middle - 9 && Math.min(a.y, b.y) < middle + 11;
  });
}

/**
 * Where each name goes: level with the end of its line, or the nearest place clear of other names and lines.
 * When nothing near is clear, it goes in the right margin, where no line ever runs.
 */
export function placeLabels(ends: End[], foot: number, margin: number): Point[] {
  const out: Point[] = ends.map(({ x, y }) => ({ x, y }));
  const placed: number[] = [];
  const order = ends.map((_, i) => i).sort((a, b) => ends[a]!.y - ends[b]!.y);
  const sides = (x: number, name: string) => ({ left: x + 9, right: x + 13 + name.length * LETTER });
  for (const i of order) {
    const { x, y, name } = ends[i]!;
    const cost = (at: Point) => {
      const mine = sides(at.x, name);
      const names = placed.filter((j) => {
        const theirs = sides(out[j]!.x, ends[j]!.name);
        return theirs.right > mine.left && theirs.left < mine.right && Math.abs(out[j]!.y - at.y) < LABEL_GAP;
      });
      const lines = ends.filter((e, j) => j !== i && crosses(e.line, mine.left, mine.right, at.y));
      // Beside another line's end, a name reads as that line's name. Next to a × it would say the wrong company closed.
      const far = (e: End) => Math.hypot(at.x - e.x, at.y - e.y);
      const wrongEnd = ends.some((e, j) => j !== i && far(e) < BESIDE && far(e) < far(ends[i]!));
      return names.length * 10 + lines.length * 3 + Number(wrongEnd);
    };
    const heights = [0, 1, -1, 2, -2, 3, -3].map((n) => y + n * LABEL_GAP).filter((h) => h >= TOP && h <= foot - 4);
    const places = [x, margin].flatMap((px) => heights.map((h) => ({ x: px, y: h })));
    let best = places[0]!;
    let least = cost(best);
    for (const at of places.slice(1)) {
      if (least === 0) break; // nothing can beat a clear place, and the nearest comes first
      const c = cost(at);
      if (c < least) [best, least] = [at, c];
    }
    out[i] = best;
    placed.push(i);
  }
  return out;
}
