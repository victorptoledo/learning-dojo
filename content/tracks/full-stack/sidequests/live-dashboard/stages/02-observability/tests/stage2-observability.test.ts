import assert from "node:assert/strict";
import { test } from "node:test";
import { childTraceparent, createLogger, Histogram, parseTraceparent, RedMetrics } from "../live.ts";

const TRACE = "4bf92f3577b34da6a3ce929d0e0e4736";

test("a traceparent header is parsed or rejected", () => {
  assert.deepEqual(parseTraceparent(`00-${TRACE}-00f067aa0ba902b7-01`), { traceId: TRACE, parentId: "00f067aa0ba902b7", sampled: true });
  assert.equal(parseTraceparent(`00-${TRACE}-00f067aa0ba902b7-00`)?.sampled, false);
  assert.equal(parseTraceparent(` 00-${TRACE}-00f067aa0ba902b7-03 `)?.sampled, true);
  for (const bad of [
    undefined,
    "",
    `00-${TRACE}-00f067aa0ba902b7`,
    `00-${TRACE.toUpperCase()}-00f067aa0ba902b7-01`,
    `00-${"0".repeat(32)}-00f067aa0ba902b7-01`,
    `00-${TRACE}-${"0".repeat(16)}-01`,
    `ff-${TRACE}-00f067aa0ba902b7-01`,
  ]) {
    assert.equal(parseTraceparent(bad), null, String(bad));
  }
});

test("the trace continues downstream with a new span", () => {
  const parent = parseTraceparent(`00-${TRACE}-00f067aa0ba902b7-00`);
  assert.equal(childTraceparent(parent, "b7ad6b7169203331", "f".repeat(32)), `00-${TRACE}-b7ad6b7169203331-00`);
  assert.equal(childTraceparent(null, "b7ad6b7169203331", "a".repeat(32)), `00-${"a".repeat(32)}-b7ad6b7169203331-01`);
});

test("logs are JSON lines with context and no secrets", () => {
  const lines: string[] = [];
  const log = createLogger((l) => lines.push(l), () => new Date("2026-03-01T10:00:00Z"));
  log.log("debug", "hidden");
  const request = log.child({ trace_id: TRACE, route: "/orders" });
  request.log("info", "order placed", { order_id: 42, password: "hunter2" });
  request.child({ attempt: 2 }).log("error", "payment failed", { Authorization: "Bearer x", accessToken: "y" });
  assert.deepEqual(lines.map((l) => JSON.parse(l)), [
    { time: "2026-03-01T10:00:00.000Z", level: "info", msg: "order placed", trace_id: TRACE, route: "/orders", order_id: 42, password: "[redacted]" },
    {
      time: "2026-03-01T10:00:00.000Z",
      level: "error",
      msg: "payment failed",
      trace_id: TRACE,
      route: "/orders",
      attempt: 2,
      Authorization: "[redacted]",
      accessToken: "[redacted]",
    },
  ]);
  const verbose: string[] = [];
  createLogger((l) => verbose.push(l), () => new Date(0), "debug").log("debug", "shown");
  assert.equal(verbose.length, 1);
});

test("a histogram counts cumulatively and estimates quantiles", () => {
  const h = new Histogram([10, 50, 100, 500]);
  for (const v of [5, 8, 20, 30, 40, 45, 60, 90, 300, 1000]) h.observe(v);
  assert.deepEqual(h.counts, [2, 6, 8, 9]);
  assert.equal(h.count, 10);
  assert.equal(h.sum, 1598);
  assert.equal(h.quantile(0.5), 10 + 40 * (3 / 4));
  assert.equal(h.quantile(0.1), 5);
  assert.equal(h.quantile(0.85), 100 + 400 * (0.5 / 1));
  assert.equal(h.quantile(0.99), 500);
  assert.ok(Number.isNaN(new Histogram([1]).quantile(0.5)));
  assert.throws(() => new Histogram([10, 10]));
  assert.throws(() => new Histogram([]));
});

test("RED metrics per route", () => {
  const red = new RedMetrics([50, 100, 250, 1000]);
  for (let i = 0; i < 18; i++) red.record("GET /orders", 200, 40);
  red.record("GET /orders", 503, 900);
  red.record("GET /orders", 200, 200);
  red.record("POST /orders", 201, 120);
  assert.deepEqual(red.snapshot(), {
    "GET /orders": { requests: 20, errors: 1, errorRatio: 0.05, p95: 250 },
    "POST /orders": { requests: 1, errors: 0, errorRatio: 0, p95: 242.5 },
  });
});
