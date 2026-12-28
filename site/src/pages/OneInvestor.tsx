import { pointedTo } from "../data";
import { SourceLinks } from "../parts/Facts";
import { links } from "../route";
import type { Investor } from "../types";

export function OneInvestor({ investor: i }: { investor: Investor }) {
  return (
    <>
      <p className="s"><a href={links.investors}>Investors</a></p>
      <h1 tabIndex={-1}>{i.name}</h1>
      <p className="lead">{i.ventures_text}, {i.rounds_text}</p>
      <p className="s m">These are only rounds this site knows about, and only ones this investor was reported to have led.</p>
      <section>
        <h2>Rounds led</h2>
        <table className="stack led" role="table">
          <thead role="rowgroup"><tr role="row">
            {["Venture", "Round", "Date", "Whole round", "Also led by", "Sources"].map((h) => <th key={h} role="columnheader" scope="col">{h}</th>)}
          </tr></thead>
          <tbody role="rowgroup">
            {i.rounds.toReversed().map((led) => {
              const { venture, round: r } = pointedTo(led);
              return (
                <tr key={r.id} role="row">
                  <th role="rowheader" scope="row"><a href={links.venture(venture.id)}><b>{venture.name}</b></a></th>
                  <td role="cell" data-l="Round">{r.label}</td>
                  <td role="cell" data-l="Date">{r.date}</td>
                  <td role="cell" data-l="Whole round">{r.amount}{r.usd && <span className="s m sub">{r.usd}</span>}</td>
                  <td role="cell" data-l="Also led by">
                    {led.also.length === 0 ? "None reported" : led.also.map((o, n) => <span key={o.id}>{n > 0 && ", "}<a href={links.investor(o.id)}>{o.name}</a></span>)}
                  </td>
                  <td role="cell" data-l="Sources" className="s"><SourceLinks ids={r.sources} /></td>
                </tr>
              );
            })}
          </tbody>
        </table>
        <p className="s m">Newest first. The amount is the whole round’s, not what this investor put in.</p>
      </section>
    </>
  );
}
