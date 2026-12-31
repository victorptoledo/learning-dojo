import assert from "node:assert/strict";
/** Runs the work and fails when it took longer than this. */
export function within<T>(milliseconds: number, work: () => T): T {
  const start = performance.now();
  const result = work();
  const took = Math.round(performance.now() - start);
  assert.ok(took <= milliseconds, `took ${took} ms, the limit is ${milliseconds} ms`);
  return result;
}
