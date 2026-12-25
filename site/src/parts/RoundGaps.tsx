import { site } from "../data";
import type { Venture } from "../types";
import { Name } from "./Mark";

/** Months between one stage and the next, beside the middle value for every venture here that made that step. */
export function RoundGaps({ ventures }: { ventures: Venture[] }) {
  const alone = ventures.length === 1;
  const steps = site.steps.filter((s) => ventures.some((v) => v.gaps[s.name]?.months != null));
  if (steps.length === 0) {
    return <p className="m">Two labelled rounds in a row are needed to show this, and they weren’t found.</p>;
  }
  const rough = steps.some((s) => ventures.some((v) => v.gaps[s.name]?.text.startsWith("roughly")));
  const longest = Math.max(60, ...ventures.flatMap((v) => Object.values(v.gaps).map((g) => g?.months ?? 0)));
  const width = (months: number) => ({ width: `${(months / longest) * 100}%` });
  return (
    <>
      {steps.map((step) => (
        <div key={step.name} className={alone ? "gap" : "gap many"}>
          <h3>{step.name}</h3>
          <ul className="plain">
            {ventures.map((v, slot) => {
              const gap = v.gaps[step.name];
              if (gap?.months == null) {
                return alone ? null : <li key={v.id} className="t none"><Name slot={slot}>{v.short_name}</Name><span className="m">{gap?.text}</span></li>;
              }
              return (
                <li key={v.id} className="t">
                  {!alone && <Name slot={slot}>{v.short_name}</Name>}
                  <span className="bar-box"><span className="b" style={{ ...width(gap.months), background: alone ? undefined : `var(--c${slot})` }} /></span>
                  <span>{gap.text}</span>
                </li>
              );
            })}
            {step.middle_months !== null && (
              <li className="t">
                {!alone && <span className="m">Middle of {step.ventures} here</span>}
                <span className="bar-box"><span className="b g" style={width(step.middle_months)} /></span>
                <span className="m">{alone && `Middle of ${step.ventures}: `}{step.middle_months} mo</span>
              </li>
            )}
          </ul>
        </div>
      ))}
      <p className="s m">
        The grey bar is the middle value for the ventures here that made that step. They were picked by hand, so it isn’t a
        market average.{rough && " A time marked “roughly” could be about 6 months out."}
      </p>
    </>
  );
}
