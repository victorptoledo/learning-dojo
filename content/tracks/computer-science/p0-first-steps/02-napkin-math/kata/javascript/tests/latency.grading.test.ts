import assert from "node:assert/strict";
import { test } from "node:test";
import { LATENCY_NS, bottleneck, costNs, human, type Plan } from "../latency.ts";

const near = (actual: number, expected: number) =>
  assert.ok(Math.abs(actual - expected) <= 1e-9 * Math.abs(expected), `${actual} is not ${expected}`);

test("the cost adds count times latency", () => {
  near(costNs([["ram", 10]]), 1_000);
  near(costNs([["l1", 3], ["l2", 2], ["l3", 1]]), 3 + 8 + 15);
  near(costNs([["cpu_cycle", 10]]), 3);
});

test("repeated operations add up", () => {
  near(costNs([["disk_seek", 1], ["ram", 1], ["disk_seek", 2]]), 30_000_100);
});

test("an empty plan costs nothing", () => {
  assert.equal(costNs([]), 0);
  assert.equal(costNs([["transatlantic_round_trip", 0]]), 0);
});

test("the cost rejects unknown operations and negative counts", () => {
  for (const json of ['[["quantum_leap", 1]]', '[["toString", 1]]', '[["ram", -1]]']) {
    assert.throws(() => costNs(JSON.parse(json) as Plan), RangeError, json);
  }
});

test("the table is unchanged", () => {
  assert.equal(LATENCY_NS.ram, 100);
  assert.equal(LATENCY_NS.dc_round_trip, 500_000);
});

const UNITS: [number, string][] = [
  [0, "0 ns"], [0.3, "0.3 ns"], [1, "1 ns"], [15, "15 ns"], [999, "999 ns"], [999.7, "1 µs"],
  [1_000, "1 µs"], [1_500, "1.5 µs"], [123_456, "123 µs"], [999_700, "1 ms"], [2_000_000, "2 ms"],
  [150_000_000, "150 ms"], [1_234_567_890, "1.23 s"], [61_000_000_000, "61 s"],
  [12_345_000_000_000, "12300 s"],
];

for (const [ns, text] of UNITS) {
  test(`${ns} ns reads ${text}`, () => {
    assert.equal(human(ns), text);
  });
}

test("a negative duration is rejected", () => {
  assert.throws(() => human(-1), RangeError);
});

test("the bottleneck and its share", () => {
  const found = bottleneck([["dc_round_trip", 200], ["ram", 5_000]]);
  assert.equal(found.operation, "dc_round_trip");
  near(found.share, 100_000_000 / 100_500_000);
});

test("the bottleneck adds repeats", () => {
  const found = bottleneck([["ssd_read_4k", 3], ["dc_round_trip", 1], ["ssd_read_4k", 3]]);
  assert.equal(found.operation, "ssd_read_4k");
  near(found.share, 600_000 / 1_100_000);
});

test("on a tie the first operation wins", () => {
  assert.deepEqual(bottleneck([["l2", 25], ["ram", 1]]), { operation: "l2", share: 0.5 });
  assert.deepEqual(bottleneck([["ram", 1], ["l2", 25]]), { operation: "ram", share: 0.5 });
});

test("a plan that costs nothing has no bottleneck", () => {
  assert.throws(() => bottleneck([]), RangeError);
  assert.throws(() => bottleneck([["ram", 0]]), RangeError);
});

test("N + 1 queries versus one", () => {
  const many = costNs([["dc_round_trip", 200]]);
  const one = costNs([["dc_round_trip", 1], ["ram", 200]]);
  assert.equal(human(many), "100 ms");
  assert.equal(human(one), "520 µs");
  assert.ok(many / one > 100);
});
