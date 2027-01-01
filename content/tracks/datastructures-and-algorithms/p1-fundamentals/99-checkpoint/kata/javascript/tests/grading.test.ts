import assert from "node:assert/strict";
import { test } from "node:test";
import { EventWindow } from "../eventWindow.ts";
import { within } from "./limit.ts";
import { seeded } from "./random.ts";

interface Event {
  timestamp: number;
  user: string;
  latency: number;
}

/** Compares every answer with a scan of the live events. */
function assertMatches(window: EventWindow, live: Event[], now: number): void {
  const latencies = live.map((event) => event.latency);
  assert.equal(window.now, now);
  assert.equal(window.count, live.length, `count at ${now}`);
  assert.equal(window.distinctUsers, new Set(live.map((event) => event.user)).size, `distinct users at ${now}`);
  for (const user of ["u0", "u1", "u2", "u3", "nobody"]) {
    assert.equal(window.countFor(user), live.filter((event) => event.user === user).length, `${user} at ${now}`);
  }
  assert.equal(window.maxLatency, live.length > 0 ? Math.max(...latencies) : undefined, `max latency at ${now}`);
  const average = latencies.reduce((sum, latency) => sum + latency, 0) / live.length;
  assert.equal(window.averageLatency, live.length > 0 ? average : undefined, `average latency at ${now}`);
}

test("random streams match a slow window", () => {
  const random = seeded(21);
  for (let round = 0; round < 40; round++) {
    const size = 1 + random(50);
    const window = new EventWindow(size);
    const events: Event[] = [];
    let now = 0;
    for (let step = 0; step < 300; step++) {
      now += random(8);
      if (random(5) === 0) {
        window.advanceTo(now);
      } else {
        const event = { timestamp: now, user: `u${random(4)}`, latency: random(6) };
        events.push(event);
        window.record(now, event.user, event.latency);
      }
      assertMatches(window, events.filter((event) => event.timestamp > now - size), now);
    }
  }
});

test("the boundary is exclusive", () => {
  const window = new EventWindow(10);
  window.record(5, "a", 1);
  window.advanceTo(14);
  assert.equal(window.count, 1, "5 > 14 - 10");
  window.advanceTo(15);
  assertMatches(window, [], 15);
});

test("equal latencies leave one at a time", () => {
  const window = new EventWindow(3);
  window.record(1, "a", 7);
  window.record(2, "b", 7);
  window.record(3, "c", 2);
  window.advanceTo(4);
  assert.equal(window.maxLatency, 7, "the second 7 is still there");
  window.advanceTo(5);
  assert.equal(window.maxLatency, 2);
});

test("bad input is refused", () => {
  assert.throws(() => new EventWindow(0), RangeError);
  const window = new EventWindow(100);
  window.record(50, "a", 1);
  assert.throws(() => window.record(49, "a", 1), RangeError);
  assert.throws(() => window.advanceTo(10), RangeError);
  assert.throws(() => window.record(60, " ", 1), RangeError);
  assert.throws(() => window.record(60, "a", -1), RangeError);
  assert.equal(window.now, 50, "a refused event does not move the clock");
  window.record(50, "b", 3);
  assert.equal(window.count, 2, "the same timestamp is fine");
});

test("a million events with a large window are fast", () => {
  const window = new EventWindow(200_000);
  within(5_000, () => {
    let checksum = 0;
    for (let t = 1; t <= 1_000_000; t++) {
      window.record(t, `user${t % 5_000}`, t % 1_000 === 0 ? 5_000 : (t * 7_919) % 1_000);
      checksum += window.count + window.distinctUsers + window.maxLatency! + window.averageLatency!;
    }
    assert.ok(checksum > 0);
  });
  assert.equal(window.count, 200_000);
  assert.equal(window.distinctUsers, 5_000);
  assert.equal(window.maxLatency, 5_000);
});
