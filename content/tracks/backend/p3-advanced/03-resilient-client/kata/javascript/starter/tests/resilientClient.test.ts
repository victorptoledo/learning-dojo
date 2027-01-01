import assert from "node:assert/strict";
import { test } from "node:test";
import { CircuitBreaker } from "../circuitBreaker.ts";
import { ResilientClient } from "../resilientClient.ts";
import { RetryPolicy } from "../retryPolicy.ts";

test("a working call is returned", async () => {
  const retry = new RetryPolicy({ maxAttempts: 3, initialDelayMs: 10, multiplier: 2, maxDelayMs: 1000 });
  const client = new ResilientClient(retry, new CircuitBreaker(5, 10_000), async () => {});
  assert.equal(await client.execute(async () => "pong"), "pong");
});
