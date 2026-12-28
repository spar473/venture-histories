import type { CSSProperties } from "react";
import { inOrder, site } from "../data";
import { roundTip, Total } from "../parts/Facts";
import { plain } from "../plain";
import { links } from "../route";
import type { Choice, Venture } from "../types";
import { useNarrow } from "../useNarrow";

export interface Filters {
  search: string;
  where: string;
  area: string;
  stage: string;
  state: string;
  sort: "group" | "raised" | "recent";
  table: boolean;
}
export const START_FILTERS: Filters = { search: "", where: "", area: "", stage: "", state: "", sort: "group", table: false };

export function AllVentures({ filters: f, onChange }: { filters: Filters; onChange: (f: Filters) => void }) {
  const set = (change: Partial<Filters>) => onChange({ ...f, ...change });
  const shown = inOrder(f.sort).filter((v) =>
    (!f.where || v.where.includes(f.where)) && (!f.area || v.areas.includes(f.area)) && (!f.stage || v.stage === f.stage)
    && (!f.state || v.state === f.state) && v.search.includes(plain(f.search)));
  const narrow = useNarrow();
  const clear = () => onChange({ ...START_FILTERS, sort: f.sort, table: f.table });
  const filtered = Boolean(f.where || f.area || f.stage || f.state || f.search);
  const asTable = (
    <button type="button" aria-pressed={f.table} aria-label="Show as a table" onClick={() => set({ table: !f.table })}>
      {narrow ? "Table" : "Show as a table"}
    </button>
  );
  const [first, second] = site.timeline;
  const lines = { "--step": `${(second?.x ?? 0) - (first?.x ?? 0)}%` } as CSSProperties; // a line at each year shown
  const draw = (list: Venture[]) => (f.table ? <Table ventures={list} /> : <Timeline ventures={list} />);
  return (
    <>
      <h1 tabIndex={-1}>Funding histories on one timeline</h1>
      <p className="lead">{site.introduction}</p>
      <p className="s m wide">{site.selection} Open a venture to see the report behind each round.</p>
      <div className="bar" role="group" aria-label="Filter and sort">
        <input type="search" placeholder={narrow ? "Name or lead investor" : "Search name or lead investor"} aria-label="Search name or lead investor" value={f.search}
          onChange={(e) => set({ search: e.target.value })} />
        {asTable}
        <select className="full" aria-label="Sort" value={f.sort} onChange={(e) => set({ sort: e.target.value as Filters["sort"] })}>
          <option value="group">Sort: by group</option>
          <option value="raised">Sort: most raised</option>
          <option value="recent">Sort: latest round</option>
        </select>
        <Pick label="Where" all="Anywhere" choices={site.filters.where} value={f.where} onPick={(where) => set({ where })} />
        <Pick label="Area" all="All areas" choices={site.filters.area} value={f.area} onPick={(area) => set({ area })} />
        <Pick label="Furthest stage" all="All stages" choices={site.filters.stage} value={f.stage} onPick={(stage) => set({ stage })} />
        <Pick label="Going or closed" all="Going or closed" choices={site.filters.state} value={f.state} onPick={(state) => set({ state })} />
      </div>
      <div className={filtered ? "found s m" : "vh"}>
        <p role="status">Showing {shown.length} of {site.ventures.length} ventures.</p>
        {filtered && shown.length > 0 && <button type="button" onClick={clear}>Clear the filters</button>}
      </div>
      {!f.table && (
        <div className="key" aria-hidden="true">
          <span><i className="k" /> a round, a little larger for more money</span>
          <span><i className="k u" /> amount or its currency not known</span>
          <span><b>×</b> closed, or entered receivership, administration or liquidation</span>
          <span><b>sold</b> bought by another company</span>
        </div>
      )}
      {shown.length === 0 ? (
        <p>No venture matches. <button type="button" onClick={clear}>Clear the filters</button></p>
      ) : (
        <div style={lines}>
          {!f.table && <Axis />}
          {f.sort !== "group" ? draw(shown) : site.groups.map((g) => {
            const members = shown.filter((v) => v.group === g.id);
            return members.length > 0 && (
              <section key={g.id} className="grp" aria-label={g.name}>
                <h2>{g.name}</h2>
                {draw(members)}
              </section>
            );
          })}
        </div>
      )}
    </>
  );
}

function Pick({ label, all, choices, value, onPick }: {
  label: string; all: string; choices: Choice[]; value: string; onPick: (id: string) => void;
}) {
  return (
    <select aria-label={label} className={value ? "on" : undefined} value={value} onChange={(e) => onPick(e.target.value)}>
      <option value="">{all}</option>
      {choices.map((c) => <option key={c.id} value={c.id}>{c.name} ({c.count})</option>)}
    </select>
  );
}

function Axis() {
  return (
    <div className="row ax" aria-hidden="true">
      <span />
      <span className="tl">
        {site.timeline.map((t, i) => <i key={t.year} className={i % 2 ? "yr o" : "yr"} style={{ left: `${t.x}%` }}>{t.year}</i>)}
      </span>
      <span className="n s m">Total raised, in US$</span>
    </div>
  );
}

function Timeline({ ventures }: { ventures: Venture[] }) {
  return ventures.map((v) => (
    <a key={v.id} className="row" href={links.venture(v.id)}>
      <span><b>{v.name}</b><span className="s m">{v.latest}</span></span>
      <span className="tl" aria-hidden="true">
        <i className="ln" style={{ left: `${v.line.from}%`, width: `${v.line.to - v.line.from}%` }} />
        {v.rounds.map((r) => (
          <i key={r.id} className={r.disclosed ? "dt" : "dt u"} data-tip={roundTip(r)}
            style={{ left: `${r.x}%`, width: r.dot, height: r.dot }} />
        ))}
        {v.closing && (
          <i className={v.closing.sold ? "x sold" : "x"} data-tip={v.closing.tip} style={{ left: `${v.line.to}%` }}>
            {v.closing.sold ? "sold" : "×"}
          </i>
        )}
      </span>
      <span className="n s"><span className="vh">Total raised: </span><Total venture={v} />{v.total_reported && <span className="m own">{v.total_reported}</span>}</span>
    </a>
  ));
}

function Table({ ventures }: { ventures: Venture[] }) {
  return (
    <table className="stack all" role="table">
      <thead role="rowgroup"><tr role="row">
        {["Venture", "Industry", "Known rounds", "Closing event", "Total raised"].map((h) => <th key={h} role="columnheader" scope="col">{h}</th>)}
      </tr></thead>
      <tbody role="rowgroup">
        {ventures.map((v) => (
          <tr key={v.id} role="row">
            <th role="rowheader" scope="row"><a href={links.venture(v.id)}>{v.name}</a><br /><span className="s m">{v.status}</span></th>
            <td role="cell" data-l="Industry">{v.industry}</td>
            <td role="cell" data-l="Known rounds" className="s">
              <ul className="plain">{v.rounds.map((r) => (
                <li key={r.id}>
                  {r.label}, {r.date}: {r.amount}{r.usd && ` (${r.usd})`}{!r.counted && " (not added)"}
                </li>
              ))}</ul>
            </td>
            <td role="cell" data-l="Closing event">
              {v.closing ? v.closing.text : "None found"}
            </td>
            <td role="cell" data-l="Total raised">{v.total}{v.total_reported && <span className="s m sub">{v.total_reported}</span>}{v.total_note && <span className="s m sub">{v.total_note}</span>}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
