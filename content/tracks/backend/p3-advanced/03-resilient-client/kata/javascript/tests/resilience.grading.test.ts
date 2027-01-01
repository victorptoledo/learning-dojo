import assert from "node:assert/strict";
import { test } from "node:test";
import { CircuitBreaker } from "../circuitBreaker.ts";
import { CircuitOpenError, TransientError } from "../errors.ts";
import { ResilientClient } from "../resilientClient.ts";
import { RetryPolicy } from "../retryPolicy.ts";

const RETRY = new RetryPolicy({ maxAttempts: 5, initialDelayMs: 100, multiplier: 2, maxDelayMs: 500 });

/** A breaker that opens for 30 s, with a clock that the tests move by hand. */
function start(failureThreshold: number) {
  let time = 0;
  const sleeps: number[] = [];
  const breaker = new CircuitBreaker(failureThreshold, 30_000, () => time);
  const client = new ResilientClient(RETRY, breaker, async (ms) => void sleeps.push(ms));
  return { breaker, client, sleeps, advance: (ms: number) => void (time += ms) };
}

/** An action that fails a number of times, and counts its calls. */
function service(failures: number, error: Error = new TransientError("down")) {
  const counter = {
    calls: 0,
    action: async () => {
      if (++counter.calls <= failures) throw error;
      return "ok";
    },
  };
  return counter;
}

async function fail(breaker: CircuitBreaker, times = 1): Promise<void> {
  for (let i = 0; i < times; i++) await assert.rejects(breaker.call(service(1).action), TransientError);
}

test("delays grow exponentially and are capped", () => {
  assert.deepEqual([1, 2, 3, 4, 5, 9].map((attempt) => RETRY.delayBefore(attempt)), [0, 100, 200, 400, 500, 500]);
});

test("transient failures are retried with the backoff delays", async () => {
  const { client, sleeps } = start(10);
  const flaky = service(2);
  assert.equal(await client.execute(flaky.action), "ok");
  assert.equal(flaky.calls, 3);
  assert.deepEqual(sleeps, [100, 200]);
});

test("permanent failures are not retried", async () => {
  const { client, sleeps } = start(10);
  const wrong = service(9, new RangeError("400: bad request"));
  await assert.rejects(client.execute(wrong.action), RangeError);
  assert.equal(wrong.calls, 1);
  assert.deepEqual(sleeps, []);
});

test("after the last attempt, the last failure is thrown", async () => {
  const { client, sleeps } = start(10);
  const down = service(99);
  await assert.rejects(client.execute(down.action), TransientError);
  assert.equal(down.calls, 5);
  assert.equal(sleeps.length, 4);
});

test("the breaker opens after consecutive failures, and fails fast", async () => {
  const { breaker } = start(3);
  const down = service(99);
  for (let i = 0; i < 3; i++) {
    assert.equal(breaker.state, "CLOSED");
    await assert.rejects(breaker.call(down.action), TransientError);
  }
  assert.equal(breaker.state, "OPEN");
  await assert.rejects(breaker.call(down.action), CircuitOpenError);
  assert.equal(down.calls, 3, "an open circuit does not call the dependency");
});

test("any error counts as a failure", async () => {
  const { breaker } = start(1);
  await assert.rejects(breaker.call(service(1, new TypeError("bug")).action), TypeError);
  assert.equal(breaker.state, "OPEN");
});

test("a success resets the failure count", async () => {
  const { breaker } = start(3);
  await fail(breaker, 2);
  assert.equal(await breaker.call(service(0).action), "ok");
  await fail(breaker, 2);
  assert.equal(breaker.state, "CLOSED", "only consecutive failures count");
});

test("after the open duration, one trial call decides", async () => {
  const { breaker, advance } = start(2);
  await fail(breaker, 2);
  advance(29_999);
  assert.equal(breaker.state, "OPEN");
  advance(1);
  assert.equal(breaker.state, "HALF_OPEN");
  await fail(breaker);
  assert.equal(breaker.state, "OPEN", "a failed trial opens it again");
  advance(30_000);
  assert.equal(await breaker.call(service(0).action), "ok");
  assert.equal(breaker.state, "CLOSED");
  await fail(breaker);
  assert.equal(breaker.state, "CLOSED", "the count starts again");
});

test("retries stop as soon as the circuit opens", async () => {
  const { client, sleeps } = start(2);
  const down = service(99);
  await assert.rejects(client.execute(down.action), CircuitOpenError);
  assert.equal(down.calls, 2);
  assert.equal(sleeps.length, 2);
});

test("calls overlap", { timeout: 5000 }, async () => {
  const { breaker } = start(1);
  const second = Promise.withResolvers<void>();
  const waiting = breaker.call(async () => {
    await second.promise;
    return "first";
  });
  assert.equal(await breaker.call(async () => "second"), "second");
  second.resolve();
  assert.equal(await waiting, "first");
});

test("only one trial runs at a time", { timeout: 5000 }, async () => {
  const { breaker, advance } = start(1);
  await fail(breaker);
  advance(30_000);
  const answer = Promise.withResolvers<string>();
  const trial = breaker.call(() => answer.promise);
  const other = service(0);
  await assert.rejects(breaker.call(other.action), CircuitOpenError);
  assert.equal(other.calls, 0);
  answer.resolve("ok");
  assert.equal(await trial, "ok");
  assert.equal(breaker.state, "CLOSED");
  assert.equal(await breaker.call(other.action), "ok");
});
