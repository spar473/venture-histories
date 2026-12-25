import { act, render } from "@testing-library/react";
import axe from "axe-core";
import { expect } from "vitest";
import { App } from "../App";
import { site } from "../data";
import type { Venture } from "../types";

export function open(hash: string) {
  history.replaceState(null, "", hash);
  return render(<App />);
}

export async function goTo(hash: string) {
  await act(async () => {
    history.replaceState(null, "", hash);
    dispatchEvent(new Event("hashchange"));
  });
}

/** Shows the site with some of a venture's fields changed, then puts them back. */
export async function changed(id: string, fields: (v: Venture) => Partial<Venture>, look: (v: Venture) => void | Promise<void>) {
  const v = site.ventures.find((o) => o.id === id)!;
  const before = { ...v };
  Object.assign(v, fields(v));
  try {
    await look(v);
  } finally {
    Object.assign(v, before);
  }
}

/** What Python writes once a person has checked every fact. */
export const everythingChecked = (v: Venture): Partial<Venture> => ({
  rounds: v.rounds.map((r) => ({ ...r, checked: true })),
  events: v.events.map((e) => ({ ...e, checked: true })),
  closing: v.closing && { ...v.closing, checked: true },
});

/** Automatic accessibility rules. Colours and layout need a real browser, so those are checked there. */
export async function expectNoAxeProblems() {
  const result = await axe.run(document.body, { rules: { "color-contrast": { enabled: false } } });
  expect(result.violations.map((v) => `${v.id}: ${v.nodes[0]?.html}`)).toEqual([]);
}
