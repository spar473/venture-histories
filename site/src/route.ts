import { useSyncExternalStore } from "react";

// Every venture, investor and comparison has its own link. The part after # never reaches a server,
// so these links work on GitHub Pages without any set-up.
export type Route =
  | { page: "all" }
  | { page: "venture"; id: string }
  | { page: "compare"; ids: string[] }
  | { page: "investors" }
  | { page: "investor"; id: string }
  | { page: "payoff" }
  | { page: "sources" }
  | { page: "missing" };

export function readRoute(hash: string): Route {
  const [page = "", ...rest] = hash.replace(/^#\/?/, "").split("/").filter(Boolean).map(decode);
  if (page === "") return { page: "all" };
  if (page === "venture" && rest.length === 1) return { page: "venture", id: rest[0]! };
  if (page === "compare") return { page: "compare", ids: rest };
  if (page === "investors" && rest.length === 0) return { page: "investors" };
  if (page === "investors" && rest.length === 1) return { page: "investor", id: rest[0]! };
  if (page === "payoff" && rest.length === 0) return { page: "payoff" };
  if (page === "sources" && rest.length === 0) return { page: "sources" };
  return { page: "missing" };
}

function decode(part: string): string {
  try {
    return decodeURIComponent(part);
  } catch {
    return part;
  }
}

export const links = {
  all: "#/",
  venture: (id: string) => `#/venture/${id}`,
  compare: (ids: string[]) => ["#/compare", ...ids].join("/"),
  investors: "#/investors",
  investor: (id: string) => `#/investors/${id}`,
  payoff: "#/payoff",
  sources: "#/sources",
};

const CHANGED = "route-replaced";

/** Changes the link without adding a step to the Back button. */
export function replaceRoute(hash: string) {
  history.replaceState(null, "", hash);
  dispatchEvent(new Event(CHANGED));
}

function subscribe(tell: () => void) {
  addEventListener("hashchange", tell);
  addEventListener(CHANGED, tell);
  return () => {
    removeEventListener("hashchange", tell);
    removeEventListener(CHANGED, tell);
  };
}

export const useHash = () => useSyncExternalStore(subscribe, () => location.hash);
