import assert from "node:assert/strict";
import { test } from "node:test";
import { TokenBucket } from "../tokenBucket.ts";

test("two tokens, then a refusal", () => {
  const bucket = new TokenBucket(2, 1, 60_000);
  assert.ok(bucket.tryAcquire());
  assert.ok(bucket.tryAcquire());
  assert.ok(!bucket.tryAcquire());
});
