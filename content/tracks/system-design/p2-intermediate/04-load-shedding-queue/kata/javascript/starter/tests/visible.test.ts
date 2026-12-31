import assert from "node:assert/strict";
import { test } from "node:test";
import { LoadSheddingQueue } from "../loadSheddingQueue.ts";
import { FakeClock } from "./fakeClock.ts";

test("critical jobs are served before sheddable ones", () => {
  const queue = new LoadSheddingQueue(10, 8, 5000, new FakeClock().now);
  queue.offer("prefetch", "sheddable");
  queue.offer("checkout", "critical");
  assert.equal(queue.poll(), "checkout");
  assert.equal(queue.poll(), "prefetch");
});
