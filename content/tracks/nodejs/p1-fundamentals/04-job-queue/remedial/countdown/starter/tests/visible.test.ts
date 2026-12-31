import assert from "node:assert/strict";
import { test } from "node:test";
import { Countdown, finished } from "../countdown.ts";

test("counts down to done", async () => {
  const ticks: number[] = [];
  const countdown = new Countdown(3, 5).start();
  countdown.on("tick", (left) => ticks.push(left));
  assert.equal(await finished(countdown), "done");
  assert.deepEqual(ticks, [3, 2, 1]);
});
