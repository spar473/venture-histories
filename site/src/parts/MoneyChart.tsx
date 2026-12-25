import { useId, useLayoutEffect, useRef, useState } from "react";
import type { Venture } from "../types";
import { useNarrow } from "../useNarrow";
import { chartShape, HEIGHT, knownRounds, placeLabels } from "./chartShape";
import { roundTip } from "./Facts";
import { Mark, Name } from "./Mark";

/** Running total against years since the first known round. One axis, shared by every venture on it. */
export function MoneyChart({ ventures, others = [] }: { ventures: Venture[]; others?: Venture[] }) {
  const box = useRef<HTMLDivElement>(null);
  const [width, setWidth] = useState(640);
  const narrow = useNarrow();
  const clip = useId();
  // Measured before the first paint, so a phone never flashes a chart wider than its screen.
  useLayoutEffect(() => {
    const el = box.current;
    if (!el || typeof ResizeObserver === "undefined") return;
    const measure = () => setWidth(Math.max(260, el.clientWidth));
    measure();
    const watch = new ResizeObserver(measure);
    watch.observe(el);
    return () => watch.disconnect();
  }, []);

  const s = chartShape(ventures, width, narrow);
  const alone = ventures.length === 1;
  const lines = ventures.map((v, slot) => ({ v, slot, known: knownRounds(v) })).filter((l) => l.known.length > 0);
  // A sold venture says so beside its name. × means closed, and it didn't close.
  const ends = lines.map(({ v }) => ({
    x: s.x(v.months), y: s.y(v.total_usd_m ?? 0), line: s.corners(v),
    name: (narrow ? v.phone_name : v.short_name) + (v.closing?.sold ? ", sold" : ""),
  }));
  const labels = placeLabels(ends, s.foot, s.right);
  const silent = ventures.filter((v) => knownRounds(v).length === 0);
  const startsLate = lines.filter(({ v, known }) => known[0]!.id !== v.rounds[0]!.id && !v.early_rounds_missing);
  const offTop = others.some(s.goesOffTheTop);
  const incomplete = lines.filter(({ v }) => v.early_rounds_missing);
  const names = ventures.map((v) => v.name).join(", ");
  if (lines.length === 0) {
    return ventures.map((v) => <p key={v.id}>{v.no_line}</p>);
  }
  return (
    <figure>
      <p className="s m">Total raised so far in US dollars, by years since the first known round. Each line across is ten times the one below.</p>
      <div ref={box}>
        <svg className="chart" width={width} height={HEIGHT} viewBox={`0 0 ${width} ${HEIGHT}`} role="img"
          aria-label={`Running total raised by ${names}. The same figures are in the table below the chart.`}>
          <clipPath id={clip}><rect x={s.left} y={s.top} width={s.right - s.left} height={s.foot - s.top} /></clipPath>
          {s.moneyMarks.map((m) => (
            <g key={m}>
              <line x1={s.left} x2={s.right} y1={s.y(m)} y2={s.y(m)} stroke="var(--line)" />
              <text x={s.left - 8} y={s.y(m) + 4} textAnchor="end">{m >= 1000 ? "US$1b" : `US$${m}m`}</text>
            </g>
          ))}
          <text className="yr" x={s.left - 12} y={HEIGHT - 10} textAnchor="end">Years</text>
          {s.yearMarks.map((y) => <text key={y} className="yr" x={s.x(y * 12)} y={HEIGHT - 10} textAnchor="middle">{y}</text>)}
          <g clipPath={`url(#${clip})`} className="others">
            {others.map((v) => <path key={v.id} d={s.line(v)} fill="none" stroke="var(--ghost)" strokeWidth={1.25} />)}
          </g>
          {lines.map(({ v, slot }) => (
            <path key={v.id} d={s.line(v)} fill="none" stroke={alone ? "var(--ink)" : `var(--c${slot})`} strokeWidth={2.5} strokeLinejoin="round" />
          ))}
          {lines.map(({ v, slot, known }, i) => (
            <g key={v.id}>
              {known.map((r) => (
                <g key={r.id} data-tip={`${v.name}. ${roundTip(r)} Total so far ${r.running}.`}>
                  <circle cx={s.x(r.months)} cy={s.y(r.running_usd_m)} r={13} fill="transparent" />
                  <Mark slot={alone ? null : slot} x={s.x(r.months)} y={s.y(r.running_usd_m)} hollow={!r.disclosed} />
                </g>
              ))}
              {v.closing && !v.closing.sold && <text className="end" data-tip={`${v.name}. ${v.closing.tip}`} x={ends[i]!.x} y={ends[i]!.y + 6} textAnchor="middle">×</text>}
              <text className="nm" data-tip={v.closing?.sold ? `${v.name}. ${v.closing.tip}` : undefined} x={labels[i]!.x + 11} y={labels[i]!.y + 4}>{ends[i]!.name}</text>
              {/* A bar in the venture's colour, not its round mark, which would look like one more round. */}
              {!alone && <rect className="under" x={labels[i]!.x + 11} y={labels[i]!.y + 8} width={24} height={3} fill={`var(--c${slot})`} />}
            </g>
          ))}
        </svg>
      </div>
      <p className="key s" aria-hidden="true">
        {lines.some((l) => l.known.some((r) => !r.disclosed)) && <span>Hollow: amount or its currency not known</span>}
        {lines.some((l) => l.v.closing && !l.v.closing.sold) && <span><b>×</b> closed, or entered receivership, administration or liquidation</span>}
      </p>
      {silent.map((v) => (
        <p key={v.id} className="s">{v.no_line}</p>
      ))}
      {startsLate.map(({ v }) => (
        <p key={v.id} className="s">{alone ? "The line" : `${v.name}’s line`} starts at the first amount known in US dollars, not at the first round.</p>
      ))}
      {incomplete.map(({ v }) => (
        <p key={v.id} className="s">Some of {v.name}’s early money isn’t known in US dollars, so {alone ? "the" : "its"} line is incomplete.</p>
      ))}
      {others.length > 0 && (
        <p className="s m">
          Grey lines are the {others.length} other ventures whose early money is all known.{offTop && " Some go off the top."}
        </p>
      )}
      <details>
        <summary>Show this chart as a table</summary>
        {ventures.map((v, slot) => (
          <table key={v.id} className="stack" role="table">
            <caption>
              {alone ? v.name : <Name slot={slot}>{v.name}</Name>}
            </caption>
            <thead role="rowgroup"><tr role="row">
              {["Round", "Date", "Years since first round", "Amount", "Total so far"].map((h) => <th key={h} role="columnheader" scope="col">{h}</th>)}
            </tr></thead>
            <tbody role="rowgroup">
              {v.rounds.map((r) => (
                <tr key={r.id} role="row">
                  <th role="rowheader" scope="row">{r.label}</th>
                  <td role="cell" data-l="Date">{r.date}</td>
                  <td role="cell" data-l="Years since first round">{r.years}</td>
                  <td role="cell" data-l="Amount">{r.amount}{!r.counted && " (not added)"}</td>
                  <td role="cell" data-l="Total so far">{r.running}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ))}
      </details>
    </figure>
  );
}
