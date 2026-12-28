import type { CSSProperties } from "react";
import { site } from "../data";

const [first, second] = site.timeline;
/** Puts a line at each year shown. It goes on whatever holds the rows. */
export const yearLines = { "--step": `${(second?.x ?? 0) - (first?.x ?? 0)}%` } as CSSProperties;

/** The years above the rows, and what the last column holds. */
export function Axis({ last }: { last: string }) {
  return (
    <div className="row ax" aria-hidden="true">
      <span />
      <span className="tl">
        {site.timeline.map((t, i) => <i key={t.year} className={i % 2 ? "yr o" : "yr"} style={{ left: `${t.x}%` }}>{t.year}</i>)}
      </span>
      <span className="n s m">{last}</span>
    </div>
  );
}
