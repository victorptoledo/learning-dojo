import type { ReactNode } from "react";

export type AccordionItem = { id: string; question: string; answer: ReactNode };

export function Accordion(_props: { items: readonly AccordionItem[] }): ReactNode {
  throw new Error("todo: write Accordion");
}
