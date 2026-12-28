import raw from "./generated/site.json";
import type { Investor, LedRound, Round, Site, Venture } from "./types";

export const site: Site = raw;

const byId = new Map(site.ventures.map((v) => [v.id, v]));
export const ventureById = (id: string): Venture | undefined => byId.get(id);
const investors = new Map(site.investors.map((i) => [i.id, i]));
export const investorById = (id: string): Investor | undefined => investors.get(id);
/** The venture and the round that an investor's entry points to. */
export function pointedTo(r: LedRound): { venture: Venture; round: Round } {
  const venture = ventureById(r.venture)!;
  return { venture, round: venture.rounds.find((x) => x.id === r.round)! };
}
export const inOrder = (order: keyof Site["orders"]): Venture[] =>
  site.orders[order].flatMap((id) => ventureById(id) ?? []);
