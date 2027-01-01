/** The latency table of the lesson: one round number per row, in nanoseconds. */
export const LATENCY_NS = {
  cpu_cycle: 0.3,
  l1: 1,
  l2: 4,
  l3: 15,
  ram: 100,
  ssd_read_4k: 100_000,
  dc_round_trip: 500_000,
  disk_seek: 10_000_000,
  transatlantic_round_trip: 150_000_000,
} as const;

export type Operation = keyof typeof LATENCY_NS;
export type Plan = readonly (readonly [operation: Operation, count: number])[];

/** The most expensive operation of a plan and its share of the total, between 0 and 1. */
export interface Bottleneck {
  operation: Operation;
  share: number;
}

/** The total cost of a plan, in nanoseconds. */
export function costNs(plan: Plan): number {
  throw new Error("todo add up count * latency for each step");
}

/** A duration with three significant digits in ns, µs, ms or s. */
export function human(ns: number): string {
  throw new Error("todo round, then pick the unit");
}

/** The operation that costs the most, and its share of the total. */
export function bottleneck(plan: Plan): Bottleneck {
  throw new Error("todo find the dominant step");
}
