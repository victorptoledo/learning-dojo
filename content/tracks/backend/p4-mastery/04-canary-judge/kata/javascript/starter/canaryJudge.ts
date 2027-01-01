import type { Thresholds, Verdict, Window } from "./models.ts";

/** The 99th percentile by nearest rank, or 0 without values. */
export function p99(latenciesMs: readonly number[]): number {
  throw new Error(`todo sort a copy of ${latenciesMs.length} values and take the nearest rank`);
}

/** Whether the canary should go further, and why not. */
export function judge(baseline: Window, canary: Window, thresholds: Thresholds): Verdict {
  throw new Error(`todo compare ${canary} with ${baseline} by the rules in the README: ${thresholds}`);
}
