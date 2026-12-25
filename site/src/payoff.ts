// The sums on the Payoff page, and nothing else. This is the only maths in the browser, because it runs on what a
// visitor types. histories/payoff.py does the same sums, and payoff.test.ts holds this file to its answers.
const MOST_ROUNDS = 20;
const MOST_MILLIONS = 10_000_000; // US$10 trillion. A bigger answer means a slip in the numbers typed
const MOST_MONTHS = 1200;

export type Typed = number | null; // null is an empty box
export interface Deal { cheque: Typed; valuation: Typed; rounds: Typed; given_up: Typed; wanted: Typed }
export interface Payoff { start: number; end: number; sale: number; money_back: number }
export type Problem = { problem: string };

/** What a sale must reach. Money in millions, given_up in percent, wanted as times the cheque. */
export function deal({ cheque, valuation, rounds, given_up, wanted }: Deal): Payoff | Problem {
  if (cheque === null) return { problem: "no_cheque" };
  if (cheque <= 0) return { problem: "cheque_zero" };
  if (valuation === null) return { problem: "no_valuation" };
  if (valuation <= 0) return { problem: "valuation_zero" };
  if (cheque > valuation) return { problem: "cheque_over_valuation" };
  if (rounds === null) return { problem: "no_rounds" };
  if (rounds < 0 || !Number.isInteger(rounds)) return { problem: "rounds_not_whole" };
  if (rounds > MOST_ROUNDS) return { problem: "too_many_rounds" };
  if (given_up === null) return { problem: "no_given_up" };
  if (given_up < 0 || given_up > 100) return { problem: "given_up_not_a_share" };
  if (given_up === 100 && rounds > 0) return { problem: "all_given_up" };
  if (wanted === null) return { problem: "no_wanted" };
  if (wanted <= 0) return { problem: "wanted_zero" };
  const kept = (1 - given_up / 100) ** rounds;
  const start = cheque / valuation;
  const sale = (wanted * valuation) / kept;
  const money_back = valuation / kept;
  if (Math.max(sale, money_back) > MOST_MILLIONS) return { problem: "too_big" };
  return { start, end: start * kept, sale, money_back };
}

/** Months the money lasts. Raised in millions, spending in thousands a month. */
export function runway({ raised, spending }: { raised: Typed; spending: Typed }): { months: number } | Problem {
  if (raised === null) return { problem: "no_raised" };
  if (raised <= 0) return { problem: "raised_zero" };
  if (spending === null) return { problem: "no_spending" };
  if (spending <= 0) return { problem: "spending_zero" };
  const months = (raised * 1000) / spending;
  return months > MOST_MONTHS ? { problem: "lasts_too_long" } : { months };
}

const fixed = (n: number, places: number) => String(Number(n.toFixed(places)));

export function inMillions(n: number): string {
  if (n < 0.05) return "under US$0.1m";
  for (const [size, letter] of [[1_000_000, "t"], [1000, "b"]] as const) {
    if (n >= size * 0.99995) return `US$${fixed(n / size, 1)}${letter}`;
  }
  return `US$${fixed(n, 1)}m`;
}

export const inPercent = (share: number) => (share < 0.0001 ? "under 0.01%" : `${fixed(share * 100, 2)}%`);

export function inMonths(months: number): string {
  if (months < 0.95) return "under 1 month";
  const text = fixed(months, months < 10 ? 1 : 0);
  return `${text} month${text === "1" ? "" : "s"}`;
}
