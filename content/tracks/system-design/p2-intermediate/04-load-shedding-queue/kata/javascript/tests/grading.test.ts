import assert from "node:assert/strict";
import { test } from "node:test";
import { LoadSheddingQueue } from "../loadSheddingQueue.ts";
import { FakeClock } from "./fakeClock.ts";

function setup(capacity: number, sheddableLimit: number, maxWaitMs = 5000) {
  const clock = new FakeClock();
  return { clock, queue: new LoadSheddingQueue(capacity, sheddableLimit, maxWaitMs, clock.now) };
}

function drain(queue: LoadSheddingQueue): string[] {
  const jobs: string[] = [];
  for (let job = queue.poll(); job !== undefined; job = queue.poll()) jobs.push(job);
  return jobs;
}

const stats = (accepted: number, rejected: number, shed: number, expired: number, served: number) =>
  ({ accepted, rejected, shed, expired, served });

test("each priority is first in first out and critical goes first", () => {
  const { queue } = setup(10, 10);
  queue.offer("s1", "sheddable");
  queue.offer("c1", "critical");
  queue.offer("s2", "sheddable");
  queue.offer("c2", "critical");
  assert.deepEqual(drain(queue), ["c1", "c2", "s1", "s2"]);
  assert.equal(queue.poll(), undefined);
});

test("sheddable work is refused past its limit but critical work is not", () => {
  const { queue } = setup(4, 2);
  assert.equal(queue.offer("s1", "sheddable"), true);
  assert.equal(queue.offer("s2", "sheddable"), true);
  assert.equal(queue.offer("s3", "sheddable"), false);
  assert.equal(queue.offer("c1", "critical"), true);
  assert.equal(queue.offer("c2", "critical"), true);
  assert.equal(queue.size(), 4);
  assert.equal(queue.offer("s4", "sheddable"), false, "the limit counts jobs of any priority");
  assert.deepEqual(queue.stats(), stats(4, 2, 0, 0, 0));
});

test("a critical job pushes out the newest sheddable job", () => {
  const { queue } = setup(3, 3);
  for (const job of ["s1", "s2", "s3"]) queue.offer(job, "sheddable");
  assert.equal(queue.offer("c1", "critical"), true);
  assert.equal(queue.stats().shed, 1);
  assert.deepEqual(drain(queue), ["c1", "s1", "s2"]);
});

test("a queue full of critical work rejects more", () => {
  const { queue } = setup(2, 1);
  assert.deepEqual(["c1", "c2", "c3"].map((job) => queue.offer(job, "critical")), [true, true, false]);
  assert.deepEqual(queue.stats(), stats(2, 1, 0, 0, 0));
});

test("jobs that waited too long are dropped not served", () => {
  const { queue, clock } = setup(10, 10, 2000);
  queue.offer("old", "critical");
  clock.advance(1500);
  queue.offer("fresh", "critical");
  queue.offer("fresh-s", "sheddable");
  clock.advance(500);
  assert.equal(queue.poll(), "fresh", "old waited exactly 2 s and is expired");
  assert.equal(queue.poll(), "fresh-s");
  assert.deepEqual(queue.stats(), stats(3, 0, 0, 1, 2));
});

test("expired jobs free room for new work", () => {
  const { queue, clock } = setup(2, 2, 1000);
  queue.offer("a", "critical");
  queue.offer("b", "sheddable");
  assert.equal(queue.offer("c", "sheddable"), false);
  clock.advance(1000);
  assert.equal(queue.offer("c", "sheddable"), true);
  assert.equal(queue.size(), 1);
  assert.equal(queue.stats().expired, 2);
});

test("a zero sheddable limit refuses all sheddable work", () => {
  const { queue } = setup(5, 0);
  assert.equal(queue.offer("s", "sheddable"), false);
  assert.equal(queue.offer("c", "critical"), true);
});

test("a burst of offers never overfills the queue", () => {
  const { queue } = setup(100, 50);
  let accepted = 0;
  for (let i = 0; i < 1000; i++) {
    if (queue.offer(`job-${i}`, "critical")) accepted++;
  }
  assert.equal(accepted, 100);
  const before = queue.stats();
  assert.deepEqual(before, stats(100, 900, 0, 0, 0));
  queue.poll();
  assert.equal(before.served, 0, "stats() is a snapshot");
});

test("impossible queues are refused", () => {
  assert.throws(() => setup(0, 0), RangeError);
  assert.throws(() => setup(5, 6), RangeError);
  assert.throws(() => setup(5, -1), RangeError);
  assert.throws(() => setup(5, 2, 0), RangeError);
});
