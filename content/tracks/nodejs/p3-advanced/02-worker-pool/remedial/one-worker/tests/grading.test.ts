import assert from "node:assert/strict";
import { setTimeout as sleep } from "node:timers/promises";
import { test } from "node:test";
import { longestInWorker } from "../ask.ts";
import { longest } from "../collatz-worker.ts";

const fixture = (name: string) => new URL(`./fixtures/${name}`, import.meta.url);

test("longest finds the number with the most steps", () => {
  assert.deepEqual(longest(2), { start: 1, steps: 0 });
  assert.deepEqual(longest(7), { start: 6, steps: 8 });
  assert.deepEqual(longest(20), { start: 18, steps: 20 });
  assert.deepEqual(longest(10_000), { start: 6171, steps: 261 });
});

test("the main thread stays free", async (t) => {
  let beats = 0;
  const timer = setInterval(() => (beats += 1), 5);
  t.after(() => clearInterval(timer));
  const answer = await longestInWorker(1_000_000);
  assert.deepEqual(answer, { start: 837_799, steps: 524 });
  assert.ok(beats >= 5, `only ${beats} timer callbacks ran during the calculation`);
});

test("an error in the worker rejects the promise", async () => {
  await assert.rejects(longestInWorker(1), { name: "RangeError", message: "below must be at least 2" });
});

test("a worker that ends without an answer rejects the promise", async () => {
  await assert.rejects(longestInWorker(10, 5_000, fixture("silent-worker.ts")), /worker exited with code 3/);
});

test("a stuck worker is terminated after the timeout", async () => {
  const shared = new SharedArrayBuffer(4);
  const counter = new Int32Array(shared);
  await assert.rejects(
    longestInWorker(shared as unknown as number, 400, fixture("stuck-worker.ts")),
    /timed out after 400 ms/,
  );
  await sleep(200);
  const before = Atomics.load(counter, 0);
  await sleep(50);
  assert.equal(Atomics.load(counter, 0), before, "the worker is still running");
});
