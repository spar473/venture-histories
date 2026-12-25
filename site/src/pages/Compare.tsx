import type { ReactNode } from "react";
import { site, ventureById } from "../data";
import { Name } from "../parts/Mark";
import { MoneyChart } from "../parts/MoneyChart";
import { RoundGaps } from "../parts/RoundGaps";
import { links, replaceRoute } from "../route";
import type { Round, Venture } from "../types";
import { useNarrow } from "../useNarrow";

const START = ["halter", "partly", "dawn-aerospace"];

/** Two or three different ventures. Fills in from the starting set when a link names fewer than two. */
export function chosen(ids: string[]): Venture[] {
  const known = [...new Set(ids)].filter((id) => ventureById(id)).slice(0, 3);
  if (known.length === 0) known.push(...START);
  if (known.length === 1) known.push(START.find((id) => id !== known[0])!);
  return known.map((id) => ventureById(id)!);
}

const FACTS: [string, (v: Venture) => ReactNode][] = [
  ["What it does", (v) => v.what],
  ["Industry", (v) => v.industry],
  ["Status", (v) => <>{v.status}{v.closing && <span className="s m sub">{v.closing.text}</span>}</>],
  ["Founded", (v) => v.founded ?? "Not found"],
  ["Total raised", (v) => <>{v.total}{v.total_note && <span className="s m sub">{v.total_note}</span>}</>],
  ["Known rounds, with extensions", (v) => v.rounds.length],
  ["First known round", (v) => <OneRound round={v.first_round} />],
  ["Latest round", (v) => <OneRound round={v.latest_round} />],
  ["Latest known valuation", (v) => (v.value ? `${v.value.text}, ${v.value.date}` : "Not known")],
  ["Investors who led", (v) => v.leads ?? "Not found"],
];

function OneRound({ round: r }: { round: Round }) {
  return <>{r.label}, {r.date}<span className="sub">{r.amount}{r.usd && <span className="s m">, {r.usd}</span>}</span></>;
}

export function Compare({ ids }: { ids: string[] }) {
  const ventures = chosen(ids);
  const unknown = ids.filter((id) => !ventureById(id));
  const pick = (slot: number, id: string) => {
    const next = ventures.map((v) => v.id);
    if (id) next[slot] = id;
    else next.splice(slot, 1);
    replaceRoute(links.compare(next));
  };
  return (
    <>
      <h1 tabIndex={-1}>Compare ventures</h1>
      <p className="lead">Lined up from each venture’s first known round, so a young one can sit beside an old one. Putting ventures side by side says nothing about how any of them will do.</p>
      {unknown.length > 0 && <p role="status">This link names a venture that isn’t on this site: {unknown.join(", ")}.</p>}
      <div className="pick">
        {[0, 1, 2].map((slot) => (
          <label key={slot}>
            <Name slot={slot}>Venture {slot + 1}</Name>
            <select value={ventures[slot]?.id ?? ""} style={{ borderBottomColor: `var(--c${slot})` }} onChange={(e) => pick(slot, e.target.value)}>
              {slot === 2 && <option value="">None</option>}
              {site.groups.map((g) => (
                <optgroup key={g.id} label={g.name}>
                  {site.ventures.filter((v) => v.group === g.id).map((v) => (
                    <option key={v.id} value={v.id} disabled={ventures.some((o, i) => i !== slot && o.id === v.id)}>{v.name}</option>
                  ))}
                </optgroup>
              ))}
            </select>
          </label>
        ))}
      </div>
      <p className="s m">To share this comparison, copy this page’s address.</p>

      <section>
        <h2>Money raised over time</h2>
        <MoneyChart ventures={ventures} />
      </section>
      <section>
        <h2>Key facts</h2>
        <SideBySide ventures={ventures} />
        <p className="s m">
          Valuations are in the currency reported, so NZ$ and A$ ones look larger than US$ ones.
        </p>
      </section>
      <section>
        <h2>Time between rounds</h2>
        <RoundGaps ventures={ventures} />
      </section>
    </>
  );
}

function SideBySide({ ventures }: { ventures: Venture[] }) {
  const narrow = useNarrow();
  const heading = (v: Venture, slot: number) => <Name slot={slot}><a href={links.venture(v.id)}>{v.name}</a></Name>;
  if (narrow) {
    return ventures.map((v, slot) => (
      <article key={v.id} className="card" style={{ borderTopColor: `var(--c${slot})` }}>
        <h3>{heading(v, slot)}</h3>
        <dl>{FACTS.map(([name, show]) => <div key={name}><dt>{name}</dt><dd>{show(v)}</dd></div>)}</dl>
      </article>
    ));
  }
  return (
    <table className="side">
      <thead><tr>
        <td />
        {ventures.map((v, slot) => <th key={v.id} scope="col" style={{ borderBottomColor: `var(--c${slot})` }}>{heading(v, slot)}</th>)}
      </tr></thead>
      <tbody>
        {FACTS.map(([name, show]) => (
          <tr key={name}><th scope="row" className="m s">{name}</th>{ventures.map((v) => <td key={v.id}>{show(v)}</td>)}</tr>
        ))}
      </tbody>
    </table>
  );
}
