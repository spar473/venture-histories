import { useState } from "react";
import { site } from "../data";
import { plain } from "../plain";
import { links } from "../route";
import type { Source } from "../types";

const sources = Object.entries(site.sources)
  .filter((entry): entry is [string, Source] => entry[1] !== undefined)
  .sort(([, a], [, b]) => a.publisher.localeCompare(b.publisher, "en") || a.title.localeCompare(b.title, "en"));

const words = (s: Source) => plain([s.publisher, s.title, ...s.ventures.map((v) => v.name)].join(" "));

export function Sources() {
  const n = site.source_counts;
  const [search, setSearch] = useState("");
  const shown = sources.filter(([, s]) => words(s).includes(plain(search)));
  const toFirms = () => {
    const heading = document.getElementById("firms");
    heading?.scrollIntoView();
    heading?.focus({ preventScroll: true });
  };
  return (
    <>
      <h1 tabIndex={-1}>Where the facts come from</h1>
      <p className="lead">
        {n.all} public reports, each linked below with the ventures it is used for.
      </p>
      <p className="s m">{site.sourced} {site.facts_dates}</p>
      <section>
        <h2>What to keep in mind</h2>
        <ul>{site.caveats.map((c) => <li key={c}>{c}</li>)}</ul>
      </section>
      <section>
        <h2>Venture facts</h2>
        <div className="bar">
          <input className="full" type="search" placeholder="Search publisher, title or venture" aria-label="Search publisher, title or venture"
            value={search} onChange={(e) => setSearch(e.target.value)} />
          <button className="full" type="button" onClick={toFirms}>Go to venture firms</button>
        </div>
        <p className="s m" role="status">Showing {shown.length} of {sources.length} sources.</p>
        <table className="stack sources" role="table">
          <thead role="rowgroup"><tr role="row">
            {["Source", "Published", "Retrieved", "Used for"].map((h) => <th key={h} role="columnheader" scope="col">{h}</th>)}
          </tr></thead>
          <tbody role="rowgroup">
            {shown.map(([id, s]) => (
              <tr key={id} role="row">
                <th role="rowheader" scope="row"><b>{s.publisher}</b><br /><a href={s.url} rel="noreferrer">{s.title}</a>{s.access === "headline" && <span className="s m"> Headline only</span>}</th>
                <td role="cell" data-l="Published">{s.published ?? "Date not shown"}</td>
                <td role="cell" data-l="Retrieved">{s.retrieved}</td>
                <td role="cell" data-l="Used for">
                  {s.ventures.map((v, i) => <span key={v.id}>{i > 0 && ", "}<a href={links.venture(v.id)}>{v.name}</a></span>)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
      <section>
        <h2 id="firms" tabIndex={-1}>New Zealand venture firms</h2>
        <p>These pages helped choose which ventures to include.</p>
        <table className="stack" role="table">
          <thead role="rowgroup"><tr role="row">
            {["Firm", "A page was read", "Result"].map((h) => <th key={h} role="columnheader" scope="col">{h}</th>)}
          </tr></thead>
          <tbody role="rowgroup">
            {site.venture_firms.map((f) => (
              <tr key={f.firm} role="row">
                <th role="rowheader" scope="row">{f.url ? <a href={f.url} rel="noreferrer">{f.firm}</a> : f.firm}</th>
                <td role="cell" data-l="A page was read">{f.read ? "Yes" : "No"}</td>
                <td role="cell" data-l="Result">{f.note}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </>
  );
}
