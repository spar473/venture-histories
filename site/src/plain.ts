/** For searching: lower case, without accents, so "matu" finds Matū. The same rule as plain() in investors.py. */
export const plain = (s: string) => s.normalize("NFKD").replace(/\p{M}/gu, "").toLowerCase().trim();

/** A number as people type it, such as "1,000", "US$2.5" or "20%". Null when the box is empty or isn't a number. */
export function read(typed: string): number | null {
  const text = typed.replace(/,(?=\d{3}(\D|$))/g, "").replace(/^\s*(US|NZ|A)?\$|%\s*$/gi, "").trim();
  return /^[-+]?(\d+\.?\d*|\.\d+)$/.test(text) ? Number(text) : null;
}
