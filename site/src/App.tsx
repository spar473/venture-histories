import { useEffect, useRef, useState } from "react";
import { site, ventureById } from "./data";
import { AllVentures, START_FILTERS } from "./pages/AllVentures";
import { chosen, Compare } from "./pages/Compare";
import { Missing } from "./pages/Missing";
import { OneVenture } from "./pages/OneVenture";
import { Payoff } from "./pages/Payoff";
import { Sources } from "./pages/Sources";
import { Correction } from "./parts/Facts";
import { Tooltip } from "./parts/Tooltip";
import { links, readRoute, useHash } from "./route";
import { usePlace } from "./usePlace";

export function App() {
  const route = readRoute(useHash());
  const venture = route.page === "venture" ? ventureById(route.id) : undefined;
  const page = route.page === "venture" && !venture ? "missing" : route.page;
  const [filters, setFilters] = useState(START_FILTERS);
  const main = useRef<HTMLElement>(null);

  const compared = route.page === "compare" ? chosen(route.ids).map((v) => v.name).join(", ") : "";
  const name = venture?.name ?? { all: "", compare: `Compare ${compared}`, payoff: "Payoff", sources: "Sources", missing: "Page not found", venture: "" }[page];
  useEffect(() => {
    document.title = name ? `${name} – Venture Histories` : "Venture Histories";
  }, [name]);

  // Changing which ventures are compared stays on the same page, so it must not move the reader.
  usePlace(venture ? links.venture(venture.id) : page, main);

  const current = (name: string) => (page === name ? "page" : undefined);
  return (
    <>
      <a className="skip" href="#main" onClick={(e) => { e.preventDefault(); main.current?.focus(); }}>
        Skip to the content
      </a>
      <header>
        <div className="w">
          <a className="brand" href={links.all}>Venture Histories</a>
          <nav aria-label="Pages">
            <a href={links.all} aria-current={current("all") ?? (venture ? "true" : undefined)}>All ventures</a>
            <a href={links.compare([])} aria-current={current("compare")}>Compare</a>
            <a href={links.payoff} aria-current={current("payoff")}>Payoff</a>
            <a href={links.sources} aria-current={current("sources")}>Sources</a>
          </nav>
          <span className="asof">Facts as of {(venture ?? site).facts_as_of}</span>
        </div>
      </header>
      <main className="w" id="main" ref={main} tabIndex={-1}>
        {page === "all" && <AllVentures filters={filters} onChange={setFilters} />}
        {venture && <OneVenture key={venture.id} venture={venture} />}
        {route.page === "compare" && <Compare ids={route.ids} />}
        {page === "payoff" && <Payoff />}
        {page === "sources" && <Sources />}
        {page === "missing" && <Missing />}
      </main>
      <footer>
        <div className="w">
          {/* The front page lists ventures with different facts dates. Elsewhere the date is in the header, or here on a phone. */}
          {page === "all" ? <>{site.facts_dates} </> :
            page !== "sources" && <span className="asof-phone">Facts as of {(venture ?? site).facts_as_of}. </span>}
          {!venture && page !== "sources" && <>{site.sourced} </>}This site gives no odds and no advice on any company.
          {!venture && <> <Correction /></>}
        </div>
      </footer>
      <Tooltip />
    </>
  );
}
