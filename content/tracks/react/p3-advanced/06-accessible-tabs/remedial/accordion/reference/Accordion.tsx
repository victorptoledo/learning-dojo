import { useId, useRef, useState, type KeyboardEvent, type ReactNode } from "react";

export type AccordionItem = { id: string; question: string; answer: ReactNode };

export function Accordion({ items }: { items: readonly AccordionItem[] }): ReactNode {
  const base = useId();
  const buttons = useRef<(HTMLButtonElement | null)[]>([]);
  const [open, setOpen] = useState<ReadonlySet<string>>(new Set());

  function toggle(id: string) {
    const next = new Set(open);
    if (!next.delete(id)) next.add(id);
    setOpen(next);
  }

  function move(event: KeyboardEvent, index: number) {
    const step = event.key === "ArrowDown" ? 1 : event.key === "ArrowUp" ? -1 : 0;
    if (step === 0) return;
    event.preventDefault();
    buttons.current[(index + step + items.length) % items.length]?.focus();
  }

  return items.map(({ id, question, answer }, index) => (
    <div key={id}>
      <h3>
        <button
          type="button"
          id={`${base}-${id}-question`}
          aria-expanded={open.has(id)}
          aria-controls={`${base}-${id}-answer`}
          ref={(element) => {
            buttons.current[index] = element;
          }}
          onClick={() => toggle(id)}
          onKeyDown={(event) => move(event, index)}
        >
          {question}
        </button>
      </h3>
      <div
        role="region"
        id={`${base}-${id}-answer`}
        aria-labelledby={`${base}-${id}-question`}
        hidden={!open.has(id)}
      >
        {answer}
      </div>
    </div>
  ));
}
