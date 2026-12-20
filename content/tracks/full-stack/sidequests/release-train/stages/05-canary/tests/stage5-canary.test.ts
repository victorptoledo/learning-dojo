import assert from "node:assert/strict";
import { test } from "node:test";
import { analyse, type CanaryPolicy, rollout, type Sample } from "../release.ts";

const POLICY: CanaryPolicy = { steps: [1, 5, 25, 100], minRequests: 500, maxErrorRateIncrease: 0.005, maxLatencyRatio: 1.2 };
const BASE: Sample = { requests: 50_000, errors: 100, p99: 400 };

test("too little traffic means wait", () => {
  assert.deepEqual(analyse(POLICY, 1, BASE, { requests: 120, errors: 0, p99: 380 }), { action: "wait", reason: "120 of 500 requests" });
});

test("a healthy canary is promoted step by step", () => {
  assert.deepEqual(analyse(POLICY, 1, BASE, { requests: 600, errors: 2, p99: 420 }), { action: "promote", to: 5 });
  assert.deepEqual(analyse(POLICY, 25, BASE, { requests: 9_000, errors: 60, p99: 480 }), { action: "promote", to: 100 });
  assert.deepEqual(analyse(POLICY, 100, BASE, { requests: 9_000, errors: 0, p99: 100 }), { action: "done" });
  assert.throws(() => analyse(POLICY, 50, BASE, BASE), /50% is not a step/);
});

test("errors or latency roll it back", () => {
  assert.deepEqual(analyse(POLICY, 5, BASE, { requests: 2_000, errors: 15, p99: 400 }), {
    action: "rollback",
    reason: "error rate 0.75% vs 0.20%",
  });
  assert.deepEqual(analyse(POLICY, 5, BASE, { requests: 2_000, errors: 4, p99: 481 }), { action: "rollback", reason: "p99 481 ms vs 400 ms" });
  assert.deepEqual(analyse(POLICY, 5, { requests: 0, errors: 0, p99: 0 }, { requests: 600, errors: 0, p99: 900 }), { action: "promote", to: 25 });
});

test("a rollout runs the whole train", () => {
  const traffic: Record<number, Sample[]> = {
    1: [{ requests: 200, errors: 0, p99: 390 }, { requests: 700, errors: 1, p99: 395 }],
    5: [{ requests: 3_000, errors: 7, p99: 410 }],
    25: [{ requests: 15_000, errors: 30, p99: 420 }],
    100: [{ requests: 60_000, errors: 120, p99: 430 }],
  };
  assert.deepEqual(
    rollout(POLICY, (w) => ({ baseline: BASE, canary: traffic[w]!.shift()! })),
    ["1%: wait (200 of 500 requests)", "1%: promote to 5%", "5%: promote to 25%", "25%: promote to 100%", "100%: done"],
  );
});

test("a bad step stops the train, and a stuck one gives up", () => {
  const bad = rollout(POLICY, (w) => ({ baseline: BASE, canary: w === 1 ? { requests: 900, errors: 1, p99: 400 } : { requests: 4_000, errors: 400, p99: 400 } }));
  assert.deepEqual(bad, ["1%: promote to 5%", "5%: rollback (error rate 10.00% vs 0.20%)"]);
  const stuck = rollout(POLICY, () => ({ baseline: BASE, canary: { requests: 10, errors: 0, p99: 1 } }), 3);
  assert.deepEqual(stuck, ["1%: wait (10 of 500 requests)", "1%: wait (10 of 500 requests)", "1%: wait (10 of 500 requests)", "1%: gave up after 3 checks"]);
});
