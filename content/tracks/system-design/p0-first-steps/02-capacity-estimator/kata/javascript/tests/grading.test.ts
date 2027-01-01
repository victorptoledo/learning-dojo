import assert from "node:assert/strict";
import { test } from "node:test";
import { downtimePerYear, parallel, serial } from "../availability.ts";
import { inFlight, peak, requestsPerSecond, serversNeeded, storageBytes } from "../estimates.ts";

function close(actual: number, expected: number): void {
  assert.ok(Math.abs(actual - expected) < 1e-12, `expected ${expected}, got ${actual}`);
}

test("requests per second round up", () => {
  assert.equal(requestsPerSecond(10_000_000, 20), 2315);
  assert.equal(requestsPerSecond(1, 1), 1, "one request a day still needs capacity");
  assert.equal(requestsPerSecond(0, 50), 0);
  assert.equal(requestsPerSecond(86_400, 1), 1);
  assert.equal(requestsPerSecond(86_401, 1), 2);
  assert.throws(() => requestsPerSecond(-1, 1), RangeError);
});

test("the peak is the average times the factor rounded up", () => {
  assert.equal(peak(2315, 3), 6945);
  assert.equal(peak(3, 1.2), 4);
  assert.equal(peak(10, 1), 10);
  assert.throws(() => peak(10, 0.5), RangeError);
});

test("storage counts every replica and refuses to lose digits", () => {
  assert.equal(storageBytes(5_000, 2_000_000, 365, 3), 5_000 * 2_000_000 * 365 * 3);
  assert.equal(storageBytes(0, 2_000_000, 365, 3), 0);
  assert.throws(() => storageBytes(Number.MAX_SAFE_INTEGER, 2, 1, 1), RangeError);
  assert.throws(() => storageBytes(-1, 10, 1, 1), RangeError);
});

test("servers keep headroom and one spare", () => {
  assert.equal(serversNeeded(7000, 1000, 70), 11, "10 to stay under 70 %, plus a spare");
  assert.equal(serversNeeded(7000, 1000, 100), 8);
  assert.equal(serversNeeded(1, 1000, 50), 2);
  assert.equal(serversNeeded(0, 1000, 50), 1, "even with no traffic you keep the spare");
  assert.throws(() => serversNeeded(100, 0, 50), RangeError);
  assert.throws(() => serversNeeded(100, 10, 0), RangeError);
  assert.throws(() => serversNeeded(100, 10, 101), RangeError);
});

test("little's law gives the requests in flight", () => {
  assert.equal(inFlight(2000, 50), 100);
  assert.equal(inFlight(7000, 200), 1400);
  assert.equal(inFlight(3, 1), 1, "a fraction of a request is still one");
  assert.equal(inFlight(0, 1000), 0);
  assert.throws(() => inFlight(1, -1), RangeError);
});

test("serial components multiply", () => {
  close(serial(0.9999, 0.999, 0.9995), 0.9999 * 0.999 * 0.9995);
  close(serial(0.999), 0.999);
  assert.throws(() => serial(), RangeError);
  assert.throws(() => serial(0.99, 99.9), RangeError);
});

test("parallel copies multiply the unavailability", () => {
  close(parallel(0.99, 2), 0.9999);
  close(parallel(0.9, 3), 0.999);
  close(parallel(0.95, 1), 0.95);
  assert.throws(() => parallel(0.99, 0), RangeError);
  assert.throws(() => parallel(-0.1, 2), RangeError);
});

test("downtime per year for the usual nines", () => {
  assert.equal(downtimePerYear(0.999), 8 * 3600 + 45 * 60 + 36);
  assert.equal(downtimePerYear(0.9999), 3154, "about 52.6 minutes");
  assert.equal(downtimePerYear(0), 365 * 86_400);
  assert.equal(downtimePerYear(1), 0);
  assert.throws(() => downtimePerYear(1.5), RangeError);
});
