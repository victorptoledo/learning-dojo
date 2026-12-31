// A window whose width the tests choose. It understands "(max-width: Npx)".
type Listener = () => void;

const lists = new Set<{ query: string; listener: Listener }>();
let width = 1000;

/** How many listeners are waiting for a change now. */
export const listenerCount = (): number => lists.size;
/** How often a listener was added since the last installScreen(). */
export let subscriptions = 0;

const matches = (query: string): boolean => width <= Number(/max-width: (\d+)px/.exec(query)?.[1]);

export function installScreen(startWidth: number): void {
  width = startWidth;
  lists.clear();
  subscriptions = 0;
  Object.defineProperty(window, "matchMedia", {
    configurable: true,
    value: (query: string) => ({
      get matches() {
        return matches(query);
      },
      addEventListener(_type: "change", listener: Listener) {
        subscriptions += 1;
        lists.add({ query, listener });
      },
      removeEventListener(_type: "change", listener: Listener) {
        for (const entry of lists) if (entry.query === query && entry.listener === listener) lists.delete(entry);
      },
    }),
  });
}

/** Changes the width and tells the queries whose answer changed. */
export function resize(next: number): void {
  const before = new Map([...lists].map((entry) => [entry, matches(entry.query)]));
  width = next;
  for (const [entry, answer] of before) if (matches(entry.query) !== answer) entry.listener();
}
