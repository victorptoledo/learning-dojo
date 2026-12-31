// The priorities of a ticket: one list, and everything else derived from it.

export const PRIORITIES = ["low", "normal", "urgent"] as const;

export type Priority = (typeof PRIORITIES)[number];

/** The hours each priority may wait. */
export const HOURS = { low: 72, normal: 24, urgent: 2 } as const satisfies Record<Priority, number>;

export function isPriority(value: unknown): value is Priority {
  return PRIORITIES.some((priority) => priority === value);
}
