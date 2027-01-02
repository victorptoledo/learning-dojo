import assert from "node:assert/strict";
import { test } from "node:test";
import { enabled, explore, finalValues, initialState, step, type Instr } from "../checker.ts";

const INCREMENT: Instr[] = [["load", "r", "x"], ["add", "r", 1], ["store", "x", "r"]];
const threads = [INCREMENT, INCREMENT];

test("one step of one thread", () => {
  const start = initialState(threads, { x: 7 });
  const after = step(threads, start, 1);
  assert.deepEqual(after.pcs, [0, 1]);
  assert.equal(after.registers[1]!.r, 7);
  assert.deepEqual(start.pcs, [0, 0]);
  assert.deepEqual(enabled(threads, after), [0, 1]);
});

test("count++ loses updates", () => {
  const report = explore(threads, { x: 0 });
  assert.deepEqual(finalValues(report, "x"), new Set([1, 2]));
  assert.equal(report.deadlock, null);
});
