import type { RatchetResult } from "./ratchetResult.ts";

/** Lets known violations stay, and fails on new ones. */
export function ratchet(baseline: ReadonlySet<string>, current: ReadonlySet<string>): RatchetResult {
  throw new Error("todo compare the baseline with the current violations");
}
