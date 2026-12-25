import raw from "./generated/site.json";
import type { Site, Venture } from "./types";

export const site: Site = raw;

const byId = new Map(site.ventures.map((v) => [v.id, v]));
export const ventureById = (id: string): Venture | undefined => byId.get(id);
export const inOrder = (order: keyof Site["orders"]): Venture[] =>
  site.orders[order].flatMap((id) => ventureById(id) ?? []);
