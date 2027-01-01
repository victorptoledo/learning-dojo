import assert from "node:assert/strict";
import { test } from "node:test";
import { RateLimiter } from "../rateLimiter.ts";
import { TokenBucket } from "../tokenBucket.ts";

const SECOND = 1000;
const HOUR = 3600 * SECOND;

/** A clock the tests move by hand. */
function manualClock() {
  let nanoseconds = 1_000_000_007n;
  return {
    now: () => nanoseconds,
    advance(ms: number) {
      nanoseconds += BigInt(ms) * 1_000_000n;
    },
  };
}

test("a bucket starts full and refuses when empty", () => {
  const bucket = new TokenBucket(3, 1, SECOND, manualClock().now);
  assert.equal(bucket.available(), 3);
  assert.deepEqual([1, 2, 3, 4].map(() => bucket.tryAcquire()), [true, true, true, false]);
  assert.equal(bucket.available(), 0);
});

test("it refills continuously and never above capacity", () => {
  const { now, advance } = manualClock();
  const bucket = new TokenBucket(10, 5, SECOND, now);
  assert.ok(bucket.tryAcquire(10));
  advance(500);
  assert.equal(bucket.available(), 2, "5 per second for half a second is 2.5 tokens");
  advance(100);
  assert.equal(bucket.available(), 3);
  advance(HOUR);
  assert.equal(bucket.available(), 10);
});

test("many small steps add up exactly", () => {
  const { now, advance } = manualClock();
  const bucket = new TokenBucket(10, 3, SECOND, now);
  bucket.tryAcquire(10);
  for (let i = 0; i < 999; i++) {
    advance(1);
    bucket.available();
  }
  assert.equal(bucket.available(), 2);
  advance(1);
  assert.equal(bucket.available(), 3);
});

test("a day without requests does not lose precision", () => {
  const { now, advance } = manualClock();
  const bucket = new TokenBucket(1000, 1000, 24 * HOUR, now);
  bucket.tryAcquire(1000);
  advance(24 * HOUR - 1);
  assert.equal(bucket.available(), 999);
  advance(1);
  assert.equal(bucket.available(), 1000);
});

test("retryAfterMs says how long until the next token", () => {
  const { now, advance } = manualClock();
  const bucket = new TokenBucket(5, 5, SECOND, now);
  assert.equal(bucket.retryAfterMs(), 0);
  bucket.tryAcquire(5);
  assert.equal(bucket.retryAfterMs(), 200);
  advance(150);
  assert.equal(bucket.retryAfterMs(), 50);
  advance(50);
  assert.equal(bucket.retryAfterMs(), 0);
});

test("waiting for retryAfterMs is always enough", () => {
  const { now, advance } = manualClock();
  const bucket = new TokenBucket(3, 3, SECOND, now);
  bucket.tryAcquire(3);
  advance(bucket.retryAfterMs());
  assert.equal(bucket.available(), 1, "the wait is rounded up, not down");
});

test("acquiring several tokens is all or nothing", () => {
  const bucket = new TokenBucket(5, 1, SECOND, manualClock().now);
  assert.ok(bucket.tryAcquire(3));
  assert.ok(!bucket.tryAcquire(3), "only 2 left");
  assert.equal(bucket.available(), 2, "a refused request takes nothing");
});

test("impossible buckets are rejected", () => {
  const { now } = manualClock();
  assert.throws(() => new TokenBucket(0, 1, SECOND, now), RangeError);
  assert.throws(() => new TokenBucket(1, 0, SECOND, now), RangeError);
  assert.throws(() => new TokenBucket(1, 1, 0, now), RangeError);
});

test("the limiter keeps one bucket per client", () => {
  const { now, advance } = manualClock();
  const limiter = new RateLimiter(2, 1, 10 * SECOND, now);
  assert.deepEqual(limiter.check("ada"), { allowed: true, remaining: 1, retryAfterMs: 0 });
  assert.deepEqual(limiter.check("ada"), { allowed: true, remaining: 0, retryAfterMs: 0 });
  assert.deepEqual(limiter.check("ada"), { allowed: false, remaining: 0, retryAfterMs: 10 * SECOND });
  assert.ok(limiter.check("linus").allowed, "linus has another bucket");
  advance(4 * SECOND);
  assert.deepEqual(limiter.check("ada"), { allowed: false, remaining: 0, retryAfterMs: 6 * SECOND });
  advance(6 * SECOND);
  assert.ok(limiter.check("ada").allowed);
});

test("concurrent requests never get more than the capacity", async () => {
  const limiter = new RateLimiter(100, 1, HOUR, manualClock().now);
  const decisions = await Promise.all(Array.from({ length: 1000 }, async () => limiter.check("hot-key")));
  assert.equal(decisions.filter(({ allowed }) => allowed).length, 100);
});
