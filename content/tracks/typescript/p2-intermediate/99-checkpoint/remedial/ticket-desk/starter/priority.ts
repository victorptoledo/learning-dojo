// The priorities of a ticket: one list, and everything else derived from it.

export const PRIORITIES = ["low", "normal", "urgent"] as const;

/** todo: derive the union from PRIORITIES. */
export type Priority = string;

/** The hours each priority may wait. todo: 72, 24 and 2, checked with satisfies. */
export const HOURS: Record<string, number> = {};

export function isPriority(value: unknown): value is Priority {
  throw new Error("todo: write isPriority()");
}
