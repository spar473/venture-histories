// The shape of site.json, which Python writes (histories/present.py). The type check compares the two.

export interface Round {
  id: string;
  label: string;
  date: string | null;
  amount: string;
  usd: string | null;
  rate: string | null; // how the US dollars were worked out, when the report used another currency
  lead: string | null;
  lead_parts: { text: string; investor: string | null }[]; // a clear lead cut into names, which link, and the words between
  value: string | null;
  note: string | null;
  sources: string[];
  disclosed: boolean;
  counted: boolean;
  checked: boolean;
  months: number;
  years: string; // "roughly 1.2" when only a year is known
  running_usd_m: number | null;
  running: string;
  x: number;
  dot: number;
}

export interface VentureEvent {
  id: string;
  date: string;
  text: string;
  types: string[];
  sources: string[];
  checked: boolean;
}

export interface LookAlike {
  id: string;
  name: string;
  industry: string;
  raised: string;
  stopped: boolean;
  outcome: string;
}

/** The first step in how a venture closed. Its date belongs to this step and to no later one. */
export interface Closing {
  text: string;
  tip: string;
  sold: boolean; // bought by another company, with nothing here saying it closed
  checked: boolean;
  figure: string;
}

export interface Venture {
  id: string;
  name: string;
  short_name: string;
  phone_name: string;
  what: string;
  areas: string[]; // the area of its industry, and AI if a source says so
  where: string[]; // its country, and "overseas" if a source says so
  stage: string;
  state: string;
  ai_source: string | null;
  overseas: { text: string; source: string } | null;
  place: string;
  industry: string;
  group: string;
  group_name: string;
  status: string;
  stopped: boolean;
  closing: Closing | null;
  founded: number | null;
  founded_sources: string[];
  total: string; // total_words and total_amount together
  total_words: string | null; // "At least about"
  total_amount: string;
  total_note: string | null;
  total_reported: string | null; // the same money in the currencies the reports gave
  total_usd_m: number | null;
  latest: string;
  value: { text: string; date: string | null } | null;
  months: number;
  followed: string;
  early_rounds_missing: boolean;
  leads: string | null;
  first_round: Round;
  latest_round: Round;
  rounds: Round[];
  events: VentureEvent[];
  conflicts: string[];
  unknown: string[];
  gaps: Record<string, { months: number | null; text: string } | undefined>;
  look_alikes: { basis: string; caution: string; ventures: LookAlike[] } | null;
  line: { from: number; to: number };
  facts_as_of: string | null; // later than the site's date for a venture added since
  no_line: string | null; // why there is no chart, when no amount is known in US dollars
  search: string;
}

/** An investor that a report says led a round, and every such round in date order. */
export interface Investor {
  id: string;
  name: string;
  ventures: number;
  ventures_text: string; // "12 ventures"
  rounds_text: string;
  rounds: LedRound[];
  search: string;
}

/** Points to a round of a venture. Its amount is the whole round's, never this investor's. */
export interface LedRound {
  venture: string;
  round: string;
  also: { id: string; name: string }[]; // who led it too
  tip: string;
}

export interface Source {
  url: string;
  publisher: string;
  title: string;
  published: string | null;
  retrieved: string | null;
  access: string;
  access_text: string;
  ventures: { id: string; name: string }[];
}

export interface Step {
  name: string;
  middle_months: number | null;
  ventures: number;
}

/** One choice in a filter, with how many ventures it leaves. */
export interface Choice {
  id: string;
  name: string;
  count: number;
}

export interface Site {
  facts_as_of: string | null;
  facts_dates: string; // which facts have which date, in full sentences
  gathered_on: string | null;
  introduction: string;
  selection: string;
  sourced: string;
  corrections: string | null;
  caveats: string[];
  timeline: { year: number; x: number }[];
  groups: { id: string; name: string }[];
  filters: { where: Choice[]; area: Choice[]; stage: Choice[]; state: Choice[] };
  orders: { group: string[]; raised: string[]; recent: string[] };
  steps: Step[];
  ventures: Venture[];
  investors: Investor[];
  who_led: string; // how many rounds have a reported lead, and how many don't
  who_led_caution: string;
  sources: Record<string, Source | undefined>;
  source_counts: { all: number; read: number; headline: number; vee: number };
  venture_firms: { firm: string; url: string; note: string; read: boolean }[];
}
