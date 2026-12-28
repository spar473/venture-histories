import type { ReactNode } from "react";
import { site, ventureById } from "../data";
import { Correction, SourceLinks, Total } from "../parts/Facts";
import { MoneyChart } from "../parts/MoneyChart";
import { RoundGaps } from "../parts/RoundGaps";
import { links } from "../route";
import type { Round, Venture } from "../types";

export function OneVenture({ venture: v }: { venture: Venture }) {
  const others = site.ventures.filter((o) => o.id !== v.id && !o.early_rounds_missing);
  const alike = v.look_alikes?.ventures.map((s) => s.id) ?? [];
  const spare = v.id === "halter" ? "partly" : "halter";
  const steps = site.steps.some((s) => v.gaps[s.name]?.months != null);
  const compare = [v.id, ...(alike.length > 0 ? alike : [spare])].slice(0, 3);
  return (
    <>
      <p className="s"><a href={links.all}>All ventures</a></p>
      <h1 tabIndex={-1}>{v.name}</h1>
      <p className="lead">{v.what}</p>
      <p className="s m">
        {v.industry}. {v.place}. {v.founded ? `Founded ${v.founded}` : "Founding year not found"}. {v.status}.
      </p>
      <div className="s m trust">
        <p>
          Each round and event has its sources linked beside it. The city, industry
          {v.stopped ? " and" : ", status and"} description have no report of their own. <Correction />
        </p>
        {v.founded !== null && <div className="inline">Founding year from: <SourceLinks ids={v.founded_sources} /></div>}
        {v.ai_source && <div className="inline">Uses AI, from: <SourceLinks ids={[v.ai_source]} /></div>}
        {v.overseas && <div className="inline">{v.overseas.text}, from: <SourceLinks ids={[v.overseas.source]} /></div>}
      </div>

      <dl className="kf">
        <Figure name="Total raised" value={<Total venture={v} />} more={[v.total_reported && `As reported: ${v.total_reported}`, v.total_note].filter(Boolean).join(". ")} />
        <Figure name="Latest round" value={v.latest_round.label} more={`${v.latest_round.amount}, ${v.latest_round.date}`} />
        <Figure name="Latest known valuation" value={v.value?.text ?? "Not known"} more={v.value?.date} />
        <Figure name={v.closing?.figure ?? "Since first known round"} value={v.followed} more={v.closing?.text} />
      </dl>

      <section className="two">
        <div>
          <h2>Money raised over time</h2>
          <MoneyChart ventures={[v]} others={others} />
        </div>
        <div>
          <h2>Raised a similar amount early on</h2>
          {v.look_alikes ? (
            <>
              <p className="s m">{v.look_alikes.basis} <b>{v.look_alikes.caution}</b></p>
              <ul className="sim plain">
                {v.look_alikes.ventures.map((s) => (
                  <li key={s.id}>
                    <a href={links.venture(s.id)}><b>{s.name}</b></a> <span className="m">{s.raised}</span>
                    <br /><span className="m">{s.industry}. {s.outcome}.</span>
                  </li>
                ))}
              </ul>
            </>
          ) : (
            <p className="m">Some of its early money isn’t known in US dollars, so there is no fair way to match it yet.</p>
          )}
          <p>
            <a className="button" href={links.compare(compare)}>
              Compare {v.name}{alike.length > 1 ? " with the first two" : ` with ${ventureById(compare[1]!)?.name}`}
            </a>
          </p>
        </div>
      </section>

      <section>
        <h2>Every known round</h2>
        <table className="stack rounds" role="table">
          <thead role="rowgroup"><tr role="row">
            {["Round", "Date", "Amount", "Led by", "Valuation", "Sources"].map((h) => <th key={h} role="columnheader" scope="col">{h}</th>)}
          </tr></thead>
          <tbody role="rowgroup">
            {v.rounds.toReversed().map((r) => (
              <tr key={r.id} role="row">
                <th role="rowheader" scope="row">
                  <b>{r.label}</b>
                  {r.note && <span className="s m note">{r.note}</span>}
                </th>
                <td role="cell" data-l="Date">{r.date}</td>
                <td role="cell" data-l="Amount">
                  {r.amount}{r.usd && <span className="s m sub">{r.usd}</span>}
                  {!r.counted && <span className="s sub">Not added to the total</span>}
                </td>
                <td role="cell" data-l="Led by"><Lead round={r} /></td>
                <td role="cell" data-l="Valuation">{r.value ?? "Not found"}</td>
                <td role="cell" data-l="Sources" className="s"><SourceLinks ids={r.sources} /></td>
              </tr>
            ))}
          </tbody>
        </table>
        <p className="s m">
          Newest first.
          {v.rounds.some((r) => r.usd?.startsWith("about")) && " “About” means this site converted the amount, at a central bank’s rate."}
          {v.value && " Reports don’t always say whether a valuation includes the new money."}
        </p>
        <Rates rounds={v.rounds} />
      </section>

      <section className={steps ? "two" : "stacked"}>
        <div>
          <h2>Time between rounds</h2>
          <RoundGaps ventures={[v]} />
        </div>
        <div className="lists">
          {v.events.length > 0 && (
            <div>
              <h2>Other events</h2>
              <ul className="plain events">
                {v.events.map((e) => (
                  <li key={e.id}><b>{e.date}.</b> {e.text}<span className="s"><SourceLinks ids={e.sources} /></span></li>
                ))}
              </ul>
            </div>
          )}
          <Notes title="Where sources disagree" notes={v.conflicts} />
          <Notes title="Still to find" notes={v.unknown} />
        </div>
      </section>
    </>
  );
}

/** Each name in a clear lead links to its investor. A doubtful lead stays as plain text, with its note. */
function Lead({ round: r }: { round: Round }) {
  if (r.lead_parts.length === 0) return r.lead ?? "Not found";
  return r.lead_parts.map((p, i) => (p.investor === null ? p.text : <a key={i} href={links.investor(p.investor)}>{p.text}</a>));
}

/** The original amount, the US dollars and the rate between them, for every round reported in another currency. */
function Rates({ rounds }: { rounds: Round[] }) {
  const converted = rounds.filter((r) => r.rate).toReversed();
  return converted.length > 0 && (
    <details>
      <summary>How the US dollar amounts were worked out</summary>
      <table className="stack rates" role="table">
        <thead role="rowgroup"><tr role="row">
          {["Round", "As reported", "In US dollars", "How"].map((h) => <th key={h} role="columnheader" scope="col">{h}</th>)}
        </tr></thead>
        <tbody role="rowgroup">
          {converted.map((r) => (
            <tr key={r.id} role="row">
              <th role="rowheader" scope="row">{r.label}, {r.date}</th>
              <td role="cell" data-l="As reported">{r.amount}</td>
              <td role="cell" data-l="In US dollars">{r.usd}</td>
              <td role="cell" data-l="How">{r.rate}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </details>
  );
}

function Notes({ title, notes }: { title: string; notes: string[] }) {
  return notes.length > 0 && (
    <div><h2>{title}</h2><ul>{notes.map((n) => <li key={n}>{n}</li>)}</ul></div>
  );
}

function Figure({ name, value, more }: { name: string; value: ReactNode; more?: string | null }) {
  return <div><dt>{name}</dt><dd><b>{value}</b>{more && <span>{more}</span>}</dd></div>;
}
