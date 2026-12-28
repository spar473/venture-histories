import { pointedTo, site } from "../data";
import { Axis, yearLines } from "../parts/Timeline";
import { plain } from "../plain";
import { links } from "../route";
import type { Investor } from "../types";

export function Investors({ search, onSearch }: { search: string; onSearch: (s: string) => void }) {
  const shown = site.investors.filter((i) => i.search.includes(plain(search)));
  const several = shown.filter((i) => i.ventures > 1);
  const one = shown.filter((i) => i.ventures === 1);
  const searched = plain(search) !== "";
  const clear = <button type="button" onClick={() => onSearch("")}>Clear the search</button>;
  return (
    <>
      <h1 tabIndex={-1}>Who led the rounds</h1>
      <p className="lead">{site.who_led}</p>
      <p className="s m wide">{site.who_led_caution}</p>
      <div className="bar">
        <input className="full" type="search" placeholder="Search investor or venture" aria-label="Search investor or venture"
          value={search} onChange={(e) => onSearch(e.target.value)} />
      </div>
      <div className={searched ? "found s m" : "vh"}>
        <p role="status">Showing {shown.length} of {site.investors.length} investors.</p>
        {searched && shown.length > 0 && clear}
      </div>
      {shown.length === 0 && <p>No investor matches, and no venture with a reported lead. {clear}</p>}
      {several.length > 0 && (
        <section className="grp" aria-labelledby="several">
          <h2 id="several">Led in two or more ventures</h2>
          <div className="key" aria-hidden="true">
            <span><i className="k" /> a round led, a little larger for more money in the whole round</span>
            <span><i className="k u" /> amount or its currency not known</span>
          </div>
          <div style={yearLines}>
            <Axis last="Rounds led" />
            {several.map((i) => <Row key={i.id} investor={i} />)}
          </div>
        </section>
      )}
      {one.length > 0 && (
        <section className="grp" aria-labelledby="one">
          <h2 id="one">Led in one venture</h2>
          <ul className="plain once">{one.map((i) => <Once key={i.id} investor={i} />)}</ul>
        </section>
      )}
    </>
  );
}

function Row({ investor: i }: { investor: Investor }) {
  // The largest dots are drawn first, so none hides a smaller one from about the same time.
  const dots = i.rounds.map((r) => ({ tip: r.tip, round: pointedTo(r).round })).toSorted((a, b) => b.round.dot - a.round.dot);
  return (
    <a className="row" href={links.investor(i.id)}>
      <span><b>{i.name}</b></span>
      <span className="tl" aria-hidden="true">
        {dots.map(({ tip, round }) => (
          <i key={round.id} className={round.disclosed ? "dt" : "dt u"} data-tip={tip}
            style={{ left: `${round.x}%`, width: round.dot, height: round.dot }} />
        ))}
      </span>
      <span className="n s">{i.ventures_text}, <span className="one">{i.rounds_text}</span></span>
    </a>
  );
}

function Once({ investor: i }: { investor: Investor }) {
  const { venture } = pointedTo(i.rounds[0]!);
  return (
    <li>
      <a href={links.investor(i.id)}><b>{i.name}</b></a>
      <span className="s">
        <a href={links.venture(venture.id)}>{venture.name}</a>
        <span className="m">: {i.rounds.map((r) => pointedTo(r).round).map((r, n) => (
          <span key={r.id}>{n > 0 && "; "}{r.label}, <span className="one">{r.date}</span></span>
        ))}</span>
      </span>
    </li>
  );
}
