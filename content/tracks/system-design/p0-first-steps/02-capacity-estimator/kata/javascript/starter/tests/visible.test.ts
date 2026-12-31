import assert from "node:assert/strict";
import { test } from "node:test";
import { parallel } from "../availability.ts";
import { requestsPerSecond } from "../estimates.ts";

test("ten million users with twenty requests a day", () => {
  assert.equal(requestsPerSecond(10_000_000, 20), 2315);
});

test("two replicas at 99 percent", () => {
  assert.ok(Math.abs(parallel(0.99, 2) - 0.9999) < 1e-12);
});
