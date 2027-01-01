import assert from "node:assert/strict";
import { test } from "node:test";
import { judge, p99 } from "../canaryJudge.ts";
import { translateOrder } from "../legacyOrders.ts";
import { LegacyDataError, type Thresholds, type Verdict, type Window } from "../models.ts";
import { RolloutController } from "../rolloutController.ts";

const THRESHOLDS: Thresholds = { minRequests: 500, maxErrorRateIncrease: 0.01, maxLatencyIncrease: 0.2 };
const PROMOTE: Verdict = { decision: "PROMOTE", reasons: [] };
const HOLD: Verdict = { decision: "HOLD", reasons: ["not enough traffic"] };
const ROLLBACK: Verdict = { decision: "ROLLBACK", reasons: ["error rate 9.00% vs 1.00%"] };

const oneTo = (n: number) => Array.from({ length: n }, (_, i) => i + 1);
const side = (requests: number, errors: number, latenciesMs: readonly number[] = oneTo(100)): Window => ({
  requests,
  errors,
  latenciesMs,
});

// The judge

test("p99 is the nearest rank", () => {
  const cases = [[oneTo(100), 99], [oneTo(200), 198], [oneTo(101), 100], [[7], 7], [[10, 1, 5], 10], [[], 0]] as const;
  for (const [latencies, expected] of cases) {
    assert.equal(p99(latencies), expected, `of ${latencies.length} values`);
  }
});

test("p99 does not reorder the array of the caller", () => {
  const latencies = [30, 10, 20];
  p99(latencies);
  assert.deepEqual(latencies, [30, 10, 20]);
});

test("too little traffic on either side means hold", () => {
  assert.deepEqual(judge(side(1_000, 0), side(499, 400), THRESHOLDS), HOLD);
  assert.deepEqual(judge(side(499, 400), side(1_000, 0), THRESHOLDS), HOLD);
  assert.deepEqual(judge(side(500, 0), side(500, 0), THRESHOLDS), PROMOTE);
});

test("the error rate is compared with the baseline, and not with zero", () => {
  assert.deepEqual(judge(side(1_000, 50), side(1_000, 60), THRESHOLDS), PROMOTE);
  const worse = judge(side(1_000, 50), side(1_000, 61), THRESHOLDS);
  assert.deepEqual(worse, { decision: "ROLLBACK", reasons: ["error rate 6.10% vs 5.00%"] });
});

test("the p99 may grow only by the allowed fraction", () => {
  const baseline = side(1_000, 0, oneTo(100).map((i) => i * 3)); // p99 297
  const withP99 = (ms: number) => side(1_000, 0, oneTo(100).map((i) => (i >= 99 ? ms : i * 3)));
  assert.deepEqual(judge(baseline, withP99(356), THRESHOLDS), PROMOTE);
  const slow = judge(baseline, withP99(357), THRESHOLDS);
  assert.deepEqual(slow, { decision: "ROLLBACK", reasons: ["p99 latency 357 ms vs 297 ms"] });
});

test("every reason is reported", () => {
  const bad = side(1_000, 100, oneTo(100).map((i) => i * 10));
  const reasons = ["error rate 10.00% vs 0.00%", "p99 latency 990 ms vs 99 ms"];
  assert.deepEqual(judge(side(1_000, 0), bad, THRESHOLDS), { decision: "ROLLBACK", reasons });
});

test("impossible counts are rejected", () => {
  assert.throws(() => judge(side(1_000, 0), side(10, 11), THRESHOLDS), RangeError);
  assert.throws(() => judge(side(10, -1), side(1_000, 0), THRESHOLDS), RangeError);
});

// The rollout

test("promotions walk the steps and stop at 100", () => {
  const rollout = new RolloutController([1, 5, 25, 50, 100]);
  assert.equal(rollout.percent, 0);
  const verdicts = [PROMOTE, PROMOTE, HOLD, PROMOTE, PROMOTE];
  assert.deepEqual(verdicts.map((verdict) => rollout.apply(verdict)), [1, 5, 5, 25, 50]);
  assert.equal(rollout.finished, false);
  assert.equal(rollout.apply(PROMOTE), 100);
  assert.equal(rollout.finished, true);
  assert.equal(rollout.apply(PROMOTE), 100);
});

test("a rollback goes to zero and blocks promotion until reset", () => {
  const rollout = new RolloutController([10, 100]);
  rollout.apply(PROMOTE);
  assert.equal(rollout.apply(ROLLBACK), 0);
  assert.throws(() => rollout.apply(PROMOTE), Error);
  assert.equal(rollout.apply(HOLD), 0);
  rollout.reset();
  assert.equal(rollout.apply(PROMOTE), 10);
});

test("the plan must make sense", () => {
  for (const steps of [[], [5, 50], [5, 5, 100], [50, 10, 100], [0, 100], [50, 150, 100], [-5, 100]]) {
    assert.throws(() => new RolloutController(steps), RangeError, `[${steps}]`);
  }
});

test("the controller keeps its own plan", () => {
  const steps = [50, 100];
  const rollout = new RolloutController(steps);
  steps[0] = 99;
  assert.equal(rollout.apply(PROMOTE), 50);
});

// The translator

const legacy = (changes: Record<string, string | undefined> = {}) => ({
  ORD_ID: "  B-7 ",
  CUST_NM: "Umbrella Corp       ",
  STAT_CD: "A",
  AMT: "000000500",
  ...changes,
});

function assertRejected(changes: Record<string, string | undefined>, field: string): void {
  assert.throws(
    () => translateOrder(legacy(changes)),
    (error) => error instanceof LegacyDataError && error.message.includes(field),
    `${JSON.stringify(changes)} should throw a LegacyDataError that names ${field}`,
  );
}

test("every status code has a meaning", () => {
  const statuses = ["A", "C", "X"].map((code) => translateOrder(legacy({ STAT_CD: code })).status);
  assert.deepEqual(statuses, ["OPEN", "CLOSED", "CANCELLED"]);
  assertRejected({ STAT_CD: "Z" }, "STAT_CD");
});

test("amounts are nine digits of cents, with a trailing minus for refunds", () => {
  const order = { id: "B-7", customer: "Umbrella Corp", status: "OPEN", totalCents: 500 };
  assert.deepEqual(translateOrder(legacy()), order);
  assert.equal(translateOrder(legacy({ AMT: "000000500-" })).totalCents, -500);
  assert.equal(translateOrder(legacy({ AMT: "000000000" })).totalCents, 0);
});

test("malformed amounts are rejected", () => {
  for (const AMT of ["12.50", "-000000500", "00000050", "0000000500", "000000500\n"]) assertRejected({ AMT }, "AMT");
});

test("a missing or blank field is named", () => {
  for (const field of ["ORD_ID", "CUST_NM", "STAT_CD", "AMT"]) {
    assertRejected({ [field]: undefined }, field);
    assertRejected({ [field]: "      " }, field);
  }
});
