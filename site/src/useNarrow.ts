import { useSyncExternalStore } from "react";

const QUERY = "(max-width: 760px)"; // the same width as the phone rules in styles.css

function subscribe(tell: () => void) {
  const query = window.matchMedia?.(QUERY);
  query?.addEventListener("change", tell);
  return () => query?.removeEventListener("change", tell);
}

export const useNarrow = () => useSyncExternalStore(subscribe, () => window.matchMedia?.(QUERY).matches ?? false);
