import assert from "node:assert/strict";
import { test } from "node:test";
import { cached, checkBudget, formatServerTiming, parseServerTiming, type Resource, slowest } from "../live.ts";

const PAGE: Resource[] = [
  { url: "/", type: "document", bytes: 18_000 },
  { url: "/app.js", type: "script", bytes: 310_000 },
  { url: "/vendor.js", type: "script", bytes: 120_000 },
  { url: "/app.css", type: "style", bytes: 40_000 },
  { url: "/hero.jpg", type: "image", bytes: 450_000 },
  { url: "/inter.woff2", type: "font", bytes: 60_000 },
];

test("a performance budget names what is over, worst first", () => {
  assert.deepEqual(checkBudget(PAGE, { script: 300_000, image: 500_000, style: 30_000, total: 800_000 }), [
    { type: "total", used: 998_000, budget: 800_000, over: 198_000 },
    { type: "script", used: 430_000, budget: 300_000, over: 130_000 },
    { type: "style", used: 40_000, budget: 30_000, over: 10_000 },
  ]);
  assert.deepEqual(checkBudget(PAGE, { font: 100_000 }), []);
  assert.deepEqual(checkBudget([], { script: 0 }), []);
});

test("Server-Timing is written and read back", () => {
  const header = formatServerTiming([
    { name: "db", dur: 53.27, desc: 'orders "by" customer' },
    { name: "cache", desc: "miss" },
    { name: "app", dur: 12 },
  ]);
  assert.equal(header, 'db;dur=53.3;desc="orders \\"by\\" customer", cache;desc="miss", app;dur=12');
  assert.deepEqual(parseServerTiming(header), [
    { name: "db", dur: 53.3, desc: 'orders "by" customer' },
    { name: "cache", desc: "miss" },
    { name: "app", dur: 12 },
  ]);
  assert.deepEqual(parseServerTiming("total;dur=120.5,edge ; dur=3"), [
    { name: "total", dur: 120.5 },
    { name: "edge", dur: 3 },
  ]);
  assert.throws(() => formatServerTiming([{ name: "bad name" }]));
});

test("the slowest step is where to look first", () => {
  assert.deepEqual(slowest('db;dur=53.3, render;dur=80;desc="React", cache'), { name: "render", dur: 80, desc: "React" });
  assert.equal(slowest("cache, edge"), null);
});

test("concurrent misses share one load and hits wait for nothing", async () => {
  let clock = 0;
  let loads = 0;
  const get = cached(
    async (key) => {
      const n = ++loads;
      await new Promise((r) => setTimeout(r, 20));
      return `${key}:${n}`;
    },
    1_000,
    () => clock,
  );
  const [a, b, c] = await Promise.all([get("x"), get("x"), get("y")]);
  assert.deepEqual([a, b, c], ["x:1", "x:1", "y:2"]);
  assert.equal(await get("x"), "x:1");
  assert.equal(loads, 2);
  clock = 999;
  assert.equal(await get("x"), "x:1");
  clock = 1_000;
  assert.equal(await get("x"), "x:3");
});

test("failures are shared but not cached", async () => {
  let calls = 0;
  const get = cached(
    async () => {
      calls++;
      if (calls === 1) throw new Error("upstream down");
      return "ok";
    },
    1_000,
    () => 0,
  );
  const results = await Promise.allSettled([get("k"), get("k")]);
  assert.deepEqual(results.map((r) => r.status), ["rejected", "rejected"]);
  assert.equal(calls, 1);
  assert.equal(await get("k"), "ok");
  assert.equal(calls, 2);
});
