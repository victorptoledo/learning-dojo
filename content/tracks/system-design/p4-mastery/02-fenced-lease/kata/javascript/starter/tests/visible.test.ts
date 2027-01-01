import assert from "node:assert/strict";
import { test } from "node:test";
import { LeaseManager } from "../leaseManager.ts";
import { FakeClock } from "./fakeClock.ts";

test("the first lease gets token one and blocks others", () => {
  const leases = new LeaseManager(10_000, new FakeClock().now);
  assert.equal(leases.tryAcquire("worker-a")?.token, 1);
  assert.equal(leases.tryAcquire("worker-b"), undefined);
});
