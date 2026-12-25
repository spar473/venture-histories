import { links } from "../route";

export function Missing() {
  return (
    <>
      <h1 tabIndex={-1}>Page not found</h1>
      <p>There is no page at this address. <a href={links.all}>See all ventures</a>.</p>
    </>
  );
}
