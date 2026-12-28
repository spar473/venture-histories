import { site } from "../data";
import type { Round, Venture } from "../types";

/** Shown only once there is an address to write to (data/corrections.json). */
export function Correction() {
  return site.corrections && (
    <a href={site.corrections} rel="noreferrer">Something wrong? Report it, with a source.</a>
  );
}

const SEEN: Record<string, string> = { headline: ". Headline only" };

/** Each source's publisher and date, and a warning when only its headline could be read. */
export function SourceLinks({ ids }: { ids: string[] }) {
  const publishers = ids.map((id) => site.sources[id]?.publisher);
  return (
    <ul className="src">
      {ids.map((id) => {
        const s = site.sources[id];
        if (!s) return null;
        return (
          <li key={id}>
            <a href={s.url} title={s.title} rel="noreferrer">
              {s.publisher}{publishers.filter((p) => p === s.publisher).length > 1 && `: ${s.title}`}
            </a>
            <span className="m">, <span className="one">{s.published ?? "date not shown"}</span>{SEEN[s.access]}</span>
          </li>
        );
      })}
    </ul>
  );
}

/** The words are smaller than the number, so totals can be compared at a glance. */
export function Total({ venture: v }: { venture: Venture }) {
  return <>{v.total_words && <small>{v.total_words} </small>}<span className="amount">{v.total_amount}</span></>;
}

export const roundTip = (r: Round) =>
  `${r.label}, ${r.date}. ${r.amount}${r.usd ? `, ${r.usd}` : ""}.${r.counted ? "" : " Not added to the total."}`;
