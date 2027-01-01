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

const UNITS = ["ns", "µs", "ms"];

/** The total cost of a plan, in nanoseconds. */
export function costNs(plan: Plan): number {
  let total = 0;
  for (const [operation, count] of plan) {
    if (!Object.hasOwn(LATENCY_NS, operation)) throw new RangeError(`unknown operation: ${operation}`);
    if (!(count >= 0)) throw new RangeError(`bad count for ${operation}: ${count}`);
    total += count * LATENCY_NS[operation];
  }
  return total;
}

/** A duration with three significant digits in ns, µs, ms or s. */
export function human(ns: number): string {
  if (ns < 0) throw new RangeError("a duration cannot be negative");
  let value = Number(ns.toPrecision(3));
  for (const unit of UNITS) {
    if (value < 1000) return `${value} ${unit}`;
    value = Number((value / 1000).toPrecision(3));
  }
  return `${value} s`;
}

/** The operation that costs the most, and its share of the total. */
export function bottleneck(plan: Plan): Bottleneck {
  // a Map keeps insertion order, so the first of equal operations stays first
  const totals = new Map<Operation, number>();
  for (const step of plan) {
    totals.set(step[0], (totals.get(step[0]) ?? 0) + costNs([step]));
  }
  const total = costNs(plan);
  if (total === 0) throw new RangeError("the plan costs nothing");
  const [operation, cost] = [...totals].reduce((worst, next) => (next[1] > worst[1] ? next : worst));
  return { operation, share: cost / total };
}
