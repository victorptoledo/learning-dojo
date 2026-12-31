import { useState, type ReactNode } from "react";
import { useMediaQuery } from "./useMediaQuery.ts";

export type Link = { href: string; text: string };

function Links({ links }: { links: readonly Link[] }): ReactNode {
  return (
    <nav aria-label="Main">
      {links.map(({ href, text }) => (
        <a key={href} href={href}>
          {text}
        </a>
      ))}
    </nav>
  );
}

function Menu({ links }: { links: readonly Link[] }): ReactNode {
  const [open, setOpen] = useState(false);
  return (
    <>
      <button type="button" aria-expanded={open} onClick={() => setOpen(!open)}>
        Menu
      </button>
      {open && <Links links={links} />}
    </>
  );
}

export function Navigation({ links }: { links: readonly Link[] }): ReactNode {
  return useMediaQuery("(max-width: 600px)") ? <Menu links={links} /> : <Links links={links} />;
}
