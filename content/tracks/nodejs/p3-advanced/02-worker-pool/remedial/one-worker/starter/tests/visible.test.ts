import assert from "node:assert/strict";
import { test } from "node:test";
import { longestInWorker } from "../ask.ts";

test("asks a worker", async () => {
  assert.deepEqual(await longestInWorker(10), { start: 9, steps: 19 });
});
