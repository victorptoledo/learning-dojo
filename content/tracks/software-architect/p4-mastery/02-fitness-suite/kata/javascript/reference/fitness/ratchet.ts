import type { RatchetResult } from "./ratchetResult.ts";

/** Lets known violations stay, and fails on new ones. */
export function ratchet(baseline: ReadonlySet<string>, current: ReadonlySet<string>): RatchetResult {
  return {
    newViolations: [...current].filter((line) => !baseline.has(line)).sort(),
    fixed: [...baseline].filter((line) => !current.has(line)).sort(),
  };
}
