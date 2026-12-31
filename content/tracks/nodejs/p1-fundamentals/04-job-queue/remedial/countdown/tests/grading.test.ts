import assert from "node:assert/strict";
import { setImmediate as turn } from "node:timers/promises";
import { test, type TestContext } from "node:test";
import { Countdown, finished } from "../countdown.ts";

function watch(countdown: Countdown): string[] {
  const seen: string[] = [];
  countdown.on("tick", (left) => seen.push(`tick ${left}`));
  countdown.on("done", () => seen.push("done"));
  countdown.on("stopped", (left) => seen.push(`stopped ${left}`));
  return seen;
}

function clock(t: TestContext) {
  t.mock.timers.enable({ apis: ["setTimeout", "setInterval"] });
  return async (ms: number) => {
    await turn();
    t.mock.timers.tick(ms);
    await turn();
  };
}

test("ticks at once and then after every step", async (t) => {
  const pass = clock(t);
  const countdown = new Countdown(2);
  const seen = watch(countdown);
  countdown.start();
  assert.deepEqual(seen, [], "the first tick comes after start() returns");
  await pass(0);
  assert.deepEqual(seen, ["tick 2"]);
  await pass(999);
  assert.deepEqual(seen, ["tick 2"]);
  await pass(1);
  assert.deepEqual(seen, ["tick 2", "tick 1"]);
  await pass(1000);
  assert.deepEqual(seen, ["tick 2", "tick 1", "done"]);
  await pass(5000);
  assert.equal(seen.length, 3);
});

test("stop ends it for good", async (t) => {
  const pass = clock(t);
  const countdown = new Countdown(3, 10);
  const seen = watch(countdown);
  countdown.start();
  await pass(10);
  countdown.stop();
  countdown.stop();
  await pass(100);
  assert.deepEqual(seen, ["tick 3", "tick 2", "stopped 2"]);
});

test("stop in the middle of a tick works too", async (t) => {
  const pass = clock(t);
  const countdown = new Countdown(3, 10);
  const seen = watch(countdown);
  countdown.on("tick", () => countdown.stop());
  countdown.start();
  await pass(0);
  await pass(100);
  assert.deepEqual(seen, ["tick 3", "stopped 3"]);
});

test("stop does nothing before the start and after the end", async (t) => {
  const pass = clock(t);
  const countdown = new Countdown(1, 10);
  const seen = watch(countdown);
  countdown.stop();
  countdown.start();
  await pass(0);
  await pass(10);
  countdown.stop();
  assert.deepEqual(seen, ["tick 1", "done"]);
});

test("refuses a bad number and a second start", () => {
  for (const from of [0, -1, 1.5, Number.NaN]) assert.throws(() => new Countdown(from), RangeError);
  const countdown = new Countdown(1, 1).start();
  assert.throws(() => countdown.start(), /already started/);
  countdown.stop();
});

test("finished tells how it ended and leaves no listener", async () => {
  const countdown = new Countdown(5, 1000).start();
  const end = finished(countdown);
  await turn();
  countdown.stop();
  assert.equal(await end, "stopped");
  await turn();
  assert.equal(countdown.listenerCount("done"), 0);
  assert.equal(countdown.listenerCount("stopped"), 0);
});
