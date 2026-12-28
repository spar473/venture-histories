import { type RefObject, useEffect, useRef } from "react";

const sameLinks = (main: RefObject<HTMLElement | null>, href: string) =>
  [...(main.current?.querySelectorAll<HTMLElement>("a") ?? [])].filter((a) => a.getAttribute("href") === href);

/** A link opens a page at its top. Back and Forward return to where the reader was on it. */
export function usePlace(place: string, main: RefObject<HTMLElement | null>) {
  const now = useRef(place);
  const scrolled = useRef(new Map<string, number>());
  const byLink = useRef(false);
  const followed = useRef(new Map<string, number>()); // which of a page's links to the same address was followed
  const hash = useRef(location.hash);

  useEffect(() => {
    const remember = () => {
      // The browser may scroll before the new page is drawn. That says nothing about the page being left.
      if (location.hash === hash.current) scrolled.current.set(now.current, window.scrollY);
    };
    const click = (e: MouseEvent) => {
      if (e.ctrlKey || e.metaKey || e.shiftKey) return; // opens another tab, so this page stays
      const link = e.target instanceof Element ? e.target.closest<HTMLElement>('a[href^="#/"]') : null;
      if (!link) return;
      byLink.current = true;
      followed.current.set(now.current, sameLinks(main, link.getAttribute("href")!).indexOf(link));
    };
    addEventListener("scroll", remember, { passive: true });
    addEventListener("click", click, true);
    return () => {
      removeEventListener("scroll", remember);
      removeEventListener("click", click, true);
    };
  }, []);

  useEffect(() => {
    hash.current = location.hash;
    const linked = byLink.current;
    byLink.current = false;
    if (now.current === place) return;
    const left = now.current;
    now.current = place;
    const back = !linked && scrolled.current.has(place);
    window.scrollTo(0, back ? scrolled.current.get(place)! : 0);
    // On Back, the focus returns to the link that was followed, so the keyboard keeps its place too.
    const links = back ? sameLinks(main, left) : [];
    const link = links[followed.current.get(place) ?? 0] ?? links[0];
    (link ?? main.current?.querySelector("h1"))?.focus({ preventScroll: true });
  });
}
