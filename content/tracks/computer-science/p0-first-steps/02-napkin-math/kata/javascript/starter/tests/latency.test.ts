import assert from "node:assert/strict";
import { test } from "node:test";
import { bottleneck, costNs, human, type Plan } from "../latency.ts";

test("two hundred queries", () => {
  const plan: Plan = [["dc_round_trip", 200], ["ram", 4_000]];
  assert.equal(costNs(plan), 100_400_000);
  assert.equal(human(costNs(plan)), "100 ms");
  assert.equal(bottleneck(plan).operation, "dc_round_trip");
});

test("microseconds", () => {
  assert.equal(human(1500), "1.5 µs");
});
