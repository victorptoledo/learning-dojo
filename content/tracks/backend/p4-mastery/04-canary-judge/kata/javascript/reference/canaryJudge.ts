import type { Thresholds, Verdict, Window } from "./models.ts";

/** The 99th percentile by nearest rank, or 0 without values. */
export function p99(latenciesMs: readonly number[]): number {
  const rank = Math.ceil((latenciesMs.length * 99) / 100);
  return latenciesMs.toSorted((a, b) => a - b)[rank - 1] ?? 0;
}

/** Whether the canary should go further, and why not. */
export function judge(baseline: Window, canary: Window, thresholds: Thresholds): Verdict {
  for (const { requests, errors } of [baseline, canary]) {
    if (errors < 0 || errors > requests) throw new RangeError("errors must be between 0 and the requests");
  }
  if (Math.min(baseline.requests, canary.requests) < thresholds.minRequests) {
    return { decision: "HOLD", reasons: ["not enough traffic"] };
  }
  const reasons: string[] = [];
  const errorsBefore = baseline.errors / baseline.requests;
  const errorsNow = canary.errors / canary.requests;
  if (errorsNow - errorsBefore > thresholds.maxErrorRateIncrease) {
    reasons.push(`error rate ${percent(errorsNow)} vs ${percent(errorsBefore)}`);
  }
  const p99Before = p99(baseline.latenciesMs);
  const p99Now = p99(canary.latenciesMs);
  if (p99Now > p99Before * (1 + thresholds.maxLatencyIncrease)) {
    reasons.push(`p99 latency ${p99Now} ms vs ${p99Before} ms`);
  }
  // ... the same for the p99 latency
  return { decision: reasons.length > 0 ? "ROLLBACK" : "PROMOTE", reasons };
}

function percent(rate: number): string {
  return `${(rate * 100).toFixed(2)}%`;
}
