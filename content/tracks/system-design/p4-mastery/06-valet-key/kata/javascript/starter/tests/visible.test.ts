import assert from "node:assert/strict";
import { test } from "node:test";
import { InMemoryBlobStore } from "../blobStore.ts";
import { ClaimCheck } from "../claimCheck.ts";
import { ValetKeys } from "../valetKeys.ts";
import { FakeClock } from "./fakeClock.ts";

test("a tampered size limit is caught", () => {
  const keys = new ValetKeys(Buffer.from("0123456789abcdef0123456789abcdef"), new FakeClock().now);
  const url = keys.issue("uploads/cat.jpg", "write", 10 * 60_000, 1_000_000);
  assert.equal(keys.verify(url, "write", 500_000), "ok");
  assert.equal(keys.verify(url.replace("max=1000000", "max=9000000000"), "write", 5_000_000), "bad-signature");
});

test("a large payload travels as a claim", async () => {
  const claims = new ClaimCheck(new InMemoryBlobStore(), 16);
  const big = new TextEncoder().encode("a payload that is longer than sixteen bytes");
  const envelope = await claims.wrap(big);
  assert.ok("claim" in envelope);
  assert.deepEqual(await claims.unwrap(envelope), big);
});
