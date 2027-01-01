import assert from "node:assert/strict";
import { test } from "node:test";
import { FencedStore } from "../fencedStore.ts";
import type { Lease } from "../lease.ts";
import { LeaseManager } from "../leaseManager.ts";
import { FakeClock } from "./fakeClock.ts";

const STALE = { name: "StaleTokenError" };

function setup() {
  const clock = new FakeClock();
  const leases = new LeaseManager(10_000, clock.now);
  const acquire = (owner: string): Lease => {
    const lease = leases.tryAcquire(owner);
    assert.ok(lease, `${owner} should get the lease`);
    return lease;
  };
  return { clock, leases, acquire };
}

test("a lease blocks everyone until it expires", () => {
  const { clock, leases, acquire } = setup();
  const a = acquire("a");
  assert.deepEqual(a, { owner: "a", token: 1, expiresAt: clock.now() + 10_000 });
  assert.equal(leases.tryAcquire("a"), undefined, "even the holder must renew, not acquire");
  clock.advance(9_999);
  assert.equal(leases.tryAcquire("b"), undefined);
  assert.deepEqual(leases.current(), a);
  clock.advance(1);
  assert.equal(leases.current(), undefined, "expired at exactly expiresAt");
  assert.equal(acquire("b").token, 2);
});

test("renewing extends the lease and keeps the token", () => {
  const { clock, leases, acquire } = setup();
  const a = acquire("a");
  clock.advance(6_000);
  assert.deepEqual(leases.renew(a), { owner: "a", token: 1, expiresAt: clock.now() + 10_000 });
  clock.advance(6_000);
  assert.equal(leases.tryAcquire("b"), undefined, "the renewal is still live");
  assert.ok(leases.renew(a), "renewing with the earlier copy of the same lease works");
});

test("an expired or superseded lease cannot be renewed", () => {
  const { clock, leases, acquire } = setup();
  const a = acquire("a");
  clock.advance(10_000);
  assert.equal(leases.renew(a), undefined, "too late");
  const b = acquire("b");
  assert.equal(leases.renew(a), undefined, "a's token is no longer the live one");
  assert.ok(leases.renew(b));
});

test("releasing lets the next owner in with a higher token", () => {
  const { leases, acquire } = setup();
  const a = acquire("a");
  assert.equal(leases.release(a), true);
  assert.equal(leases.release(a), false, "already released");
  const b = acquire("b");
  assert.equal(b.token, 2);
  assert.equal(leases.release(a), false, "a stale lease cannot release the live one");
  assert.deepEqual(leases.current(), b);
  assert.equal(leases.renew(a), undefined);
});

test("tokens strictly increase across every handover", () => {
  const { clock, leases, acquire } = setup();
  for (let i = 0; i < 20; i++) {
    const lease = acquire(`w${i}`);
    assert.equal(lease.token, i + 1);
    if (i % 2 === 0) leases.release(lease);
    else clock.advance(11_000);
  }
});

test("the store rejects a holder that woke up after losing its lease", () => {
  const { clock, acquire } = setup();
  const store = new FencedStore();
  const a = acquire("a");
  store.write("report", "A started", a.token);
  clock.advance(15_000);
  const b = acquire("b");
  store.write("report", "B", b.token);
  assert.throws(() => store.write("report", "A", a.token), STALE);
  assert.equal(store.read("report"), "B");
  assert.equal(store.highestToken(), 2);
});

test("the holder may write many times and newer tokens always pass", () => {
  const store = new FencedStore();
  assert.equal(store.highestToken(), 0);
  store.write("k", "1", 5);
  store.write("k", "2", 5);
  store.write("other", "x", 7);
  assert.equal(store.read("k"), "2");
  assert.throws(() => store.write("k", "3", 6), STALE);
  assert.equal(store.read("k"), "2", "a rejected write changes nothing");
  assert.equal(store.read("missing"), undefined);
});

test("it is safe to act only before the margin", () => {
  const { clock, leases, acquire } = setup();
  const a = acquire("a");
  assert.equal(leases.isSafeToAct(a, 2_000), true);
  clock.advance(7_999);
  assert.equal(leases.isSafeToAct(a, 2_000), true);
  clock.advance(1);
  assert.equal(leases.isSafeToAct(a, 2_000), false, "inside the safety margin");
  const renewed = leases.renew(a);
  assert.ok(renewed);
  assert.equal(leases.isSafeToAct(renewed, 2_000), true);
  leases.release(renewed);
  assert.equal(leases.isSafeToAct(renewed, 2_000), false, "released");
});

test("only one of many concurrent callers gets the lease", async () => {
  const { leases } = setup();
  const attempts = Array.from({ length: 16 }, async (_, i) => {
    await Promise.resolve();
    return leases.tryAcquire(`w${i}`);
  });
  const won = (await Promise.all(attempts)).filter((lease) => lease !== undefined);
  assert.deepEqual(won.map((lease) => lease.token), [1]);
});

test("a lease must last a positive time", () => {
  assert.throws(() => new LeaseManager(0, Date.now), RangeError);
  assert.throws(() => new LeaseManager(-1, Date.now), RangeError);
});
