import { type ReactNode, useId, useState } from "react";
import { site } from "../data";
import { deal, inMillions, inMonths, inPercent, runway } from "../payoff";
import { read } from "../plain";

// A deal and a spending figure that no company here has. A visitor types over them.
const EXAMPLE = { cheque: "0.25", valuation: "10", rounds: "3", given_up: "20", wanted: "10", raised: "2", spending: "80" };
type Name = keyof typeof EXAMPLE;

/** What to say when the numbers can't work, and which box to look at. */
export const PROBLEMS: Record<string, [Name, string]> = {
  no_cheque: ["cheque", "Type the cheque as a number."],
  cheque_zero: ["cheque", "The cheque has to be more than zero."],
  no_valuation: ["valuation", "Type the valuation as a number."],
  valuation_zero: ["valuation", "The valuation has to be more than zero."],
  cheque_over_valuation: ["cheque", "The cheque is bigger than the whole company. The valuation after the round includes the cheque, so it can’t be smaller."],
  no_rounds: ["rounds", "Type how many later rounds there are. It can be 0."],
  rounds_not_whole: ["rounds", "Later rounds has to be a whole number, such as 0 or 3."],
  too_many_rounds: ["rounds", "That’s too many rounds for this page. Type 20 or fewer."],
  no_given_up: ["given_up", "Type the share given up in each round. It can be 0."],
  given_up_not_a_share: ["given_up", "The share given up has to be between 0% and 100%."],
  all_given_up: ["given_up", "Giving up 100% leaves you with nothing, so no sale could pay you back."],
  no_wanted: ["wanted", "Type the return you want as a number."],
  wanted_zero: ["wanted", "The return has to be more than zero. 1 means getting your money back."],
  too_big: ["given_up", "The sale would have to top US$10 trillion. Check the numbers."],
  no_raised: ["raised", "Type the money raised as a number."],
  raised_zero: ["raised", "The money raised has to be more than zero."],
  no_spending: ["spending", "Type the net spending as a number."],
  spending_zero: ["spending", "With no net spending, the money doesn’t run out. Type a number above zero to see a date it would."],
  lasts_too_long: ["spending", "At that rate it lasts more than 100 years. Check the numbers."],
};

export function Payoff() {
  const [typed, setTyped] = useState(EXAMPLE);
  const n = (name: Name) => read(typed[name]);
  const paid = deal({ cheque: n("cheque"), valuation: n("valuation"), rounds: n("rounds"), given_up: n("given_up"), wanted: n("wanted") });
  const lasts = runway({ raised: n("raised"), spending: n("spending") });
  const wrong = [paid, lasts].flatMap((x) => ("problem" in x ? [PROBLEMS[x.problem]![0]] : []));
  const box = (name: Name, label: string) => (
    <Box label={label} value={typed[name]} wrong={wrong.includes(name)} onChange={(value) => setTyped({ ...typed, [name]: value })} />
  );
  const step = site.steps[0]!;
  return (
    <>
      <h1 tabIndex={-1}>What would have to be true?</h1>
      <p className="lead">Type a deal, and see how big the company must become for it to pay off.</p>
      <section className="two even">
        <div>
          <h2>Your deal</h2>
          <p className="s m">Example numbers, not a real company’s. Type your own.</p>
          <div className="boxes">
            {box("cheque", "Cheque, US$ million")}
            {box("valuation", "Valuation after the round, US$ million")}
            {box("rounds", "Later rounds before a sale")}
            {box("given_up", "Share given up in each, %")}
            {box("wanted", "Return you want, times your money")}
          </div>
        </div>
        <Answer title="It must sell for about" problem={"problem" in paid ? paid.problem : null}
          always={<p className="s m">This leaves out payout preferences, fees, tax and new shares for staff.</p>}>
          {!("problem" in paid) && (
            <>
              <p className="big">{inMillions(paid.sale)}</p>
              <p>
                You start with {inPercent(paid.start)} of the company and end with {inPercent(paid.end)}.
                {" "}Just getting your money back takes a sale of {inMillions(paid.money_back)}.
              </p>
            </>
          )}
        </Answer>
      </section>
      <section className="two even">
        <div>
          <h2>How long does the money last?</h2>
          <p className="s m">Net spending is what goes out in a month, less what comes in.</p>
          <div className="boxes">
            {box("raised", "Money raised, US$ million")}
            {box("spending", "Net spending a month, US$ thousand")}
          </div>
        </div>
        <Answer title="It runs out in about" problem={"problem" in lasts ? lasts.problem : null}
          always={step.middle_months !== null && (
            <p>
              On this site, the middle time from seed to Series A is {step.middle_months} months, across {step.ventures} ventures.
              {" "}Ventures that never raised again aren’t counted, so the usual wait is longer than it looks.
            </p>
          )}>
          {!("problem" in lasts) && <p className="big">{inMonths(lasts.months)}</p>}
        </Answer>
      </section>
    </>
  );
}

function Box({ label, value, wrong, onChange }: { label: string; value: string; wrong: boolean; onChange: (value: string) => void }) {
  return (
    <label>
      {label}
      <input type="text" inputMode="decimal" autoComplete="off" value={value} aria-invalid={wrong} onChange={(e) => onChange(e.target.value)} />
    </label>
  );
}

/** A screen reader reads the answer again when it changes, but not the words that are always there. */
function Answer({ title, problem, always, children }: { title: string; problem: string | null; always: ReactNode; children: ReactNode }) {
  const id = useId();
  return (
    <div role="group" aria-labelledby={id}>
      <h2 id={id}>{title}</h2>
      <div role="status">{problem && <p className="fix">{PROBLEMS[problem]![1]}</p>}{children}</div>
      {always}
    </div>
  );
}
