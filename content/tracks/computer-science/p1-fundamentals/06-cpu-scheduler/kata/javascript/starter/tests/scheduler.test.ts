import assert from "node:assert/strict";
import { test } from "node:test";
import { average, fcfs, metrics } from "../scheduler.ts";

const JOBS = [
  { name: "A", arrival: 0, burst: 8 },
  { name: "B", arrival: 1, burst: 4 },
  { name: "C", arrival: 2, burst: 9 },
  { name: "D", arrival: 3, burst: 5 },
];

test("fcfs runs jobs in arrival order", () => {
  assert.deepEqual(fcfs(JOBS), [
    { name: "A", start: 0, end: 8 },
    { name: "B", start: 8, end: 12 },
    { name: "C", start: 12, end: 21 },
    { name: "D", start: 21, end: 26 },
  ]);
});

test("the metrics of fcfs", () => {
  const result = metrics(JOBS, fcfs(JOBS));
  assert.deepEqual(result.turnaround, new Map([["A", 8], ["B", 11], ["C", 19], ["D", 23]]));
  assert.equal(average(result.waiting), 8.75);
});
