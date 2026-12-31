import type { ReactNode } from "react";

export type Link = { href: string; text: string };

export function Navigation(_props: { links: readonly Link[] }): ReactNode {
  throw new Error("todo: write Navigation");
}
