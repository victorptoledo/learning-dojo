import assert from "node:assert/strict";
import { test } from "node:test";
import { judge } from "../canaryJudge.ts";
import { translateOrder } from "../legacyOrders.ts";

test("a healthy canary is promoted", () => {
  const baseline = { requests: 1_000, errors: 10, latenciesMs: [100, 120, 140] };
  const canary = { requests: 1_000, errors: 11, latenciesMs: [100, 125, 145] };
  const thresholds = { minRequests: 500, maxErrorRateIncrease: 0.01, maxLatencyIncrease: 0.2 };
  assert.deepEqual(judge(baseline, canary, thresholds), { decision: "PROMOTE", reasons: [] });
});

test("a legacy order is translated", () => {
  const record = { ORD_ID: "A-1001  ", CUST_NM: "ACME LTD            ", STAT_CD: "C", AMT: "000012345" };
  const order = { id: "A-1001", customer: "ACME LTD", status: "CLOSED", totalCents: 12_345 };
  assert.deepEqual(translateOrder(record), order);
});
