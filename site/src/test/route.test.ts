import { expect, test } from "vitest";
import { links, readRoute } from "../route";

test("every kind of link reads back as the page it was made for", () => {
  expect(readRoute(links.all)).toEqual({ page: "all" });
  expect(readRoute("")).toEqual({ page: "all" });
  expect(readRoute(links.venture("winely"))).toEqual({ page: "venture", id: "winely" });
  expect(readRoute(links.compare(["halter", "partly"]))).toEqual({ page: "compare", ids: ["halter", "partly"] });
  expect(readRoute(links.compare([]))).toEqual({ page: "compare", ids: [] });
  expect(readRoute(links.sources)).toEqual({ page: "sources" });
  expect(readRoute(links.investors)).toEqual({ page: "investors" });
  expect(readRoute(links.investor("blackbird"))).toEqual({ page: "investor", id: "blackbird" });
  expect(readRoute(links.payoff)).toEqual({ page: "payoff" });
});

test("an address that means nothing is a missing page, not a crash", () => {
  expect(readRoute("#/nope")).toEqual({ page: "missing" });
  expect(readRoute("#/venture")).toEqual({ page: "missing" });
  expect(readRoute("#/investors/blackbird/more")).toEqual({ page: "missing" });
  expect(readRoute("#/venture/%E0%A4%A")).toEqual({ page: "venture", id: "%E0%A4%A" });
});
