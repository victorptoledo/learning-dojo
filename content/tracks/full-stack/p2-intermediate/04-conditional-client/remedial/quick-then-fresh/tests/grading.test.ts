import assert from "node:assert/strict";
import { test } from "node:test";
import { setImmediate as tick } from "node:timers/promises";
import { QueryCache } from "../cache.ts";

/** A cache whose answers the test gives by hand. */
function setup() {
  const waiting: { key: string; answer: (data: string) => Promise<void>; fail: (error: Error) => Promise<void> }[] = [];
  const time = { now: 5000 };
  const load = (key: string) => {
    const { promise, resolve, reject } = Promise.withResolvers<string>();
    waiting.push({
      key,
      answer: async (data) => (resolve(data), void (await tick())),
      fail: async (error) => (reject(error), void (await tick())),
    });
    return promise;
  };
  const cache = new QueryCache(load, 100, () => time.now);
  const show = (key = "a") => {
    const { data, error, loading } = cache.get(key);
    return `${data ?? "-"} ${error instanceof Error ? error.message : "ok"} ${loading ? "loading" : "idle"}`;
  };
  const request = (i: number) => waiting[i] ?? assert.fail(`load number ${i + 1} never started`);
  return { cache, waiting, time, show, request };
}

test("fresh data is not loaded again, old data is shown while loading", async () => {
  const { waiting, time, show, request } = setup();
  assert.equal(show(), "- ok loading");
  await request(0).answer("one");
  time.now += 99;
  assert.equal(show(), "one ok idle");
  assert.equal(waiting.length, 1);
  time.now += 1;
  assert.equal(show(), "one ok loading");
  await request(1).answer("two");
  assert.equal(show(), "two ok idle");
});

test("one load at a time for each key", async () => {
  const { waiting, show, request } = setup();
  show();
  show();
  show("b");
  assert.deepEqual(waiting.map(({ key }) => key), ["a", "b"]);
  await request(1).answer("B");
  assert.equal(show("b"), "B ok idle");
  assert.equal(show("a"), "- ok loading");
});

test("a failure keeps the old data", async () => {
  const { waiting, time, show, request } = setup();
  show();
  await request(0).answer("one");
  time.now += 100;
  show();
  await request(1).fail(new Error("offline"));
  assert.equal(show(), "one offline idle");
  time.now += 99;
  show();
  assert.equal(waiting.length, 2);
  time.now += 1;
  assert.equal(show(), "one offline loading");
  await request(2).answer("three");
  assert.equal(show(), "three ok idle");
});

test("listeners hear about every change of their key", async () => {
  const { cache, show, request, waiting } = setup();
  const seen: string[] = [];
  const stop = cache.subscribe("a", () => seen.push(show()));
  cache.subscribe("b", () => assert.fail("not my key"));
  show();
  await request(0).answer("one");
  assert.deepEqual(seen, ["- ok loading", "one ok idle"]);
  stop();
  cache.invalidate("a");
  assert.equal(waiting.length, 1, "nobody looks at it");
  assert.equal(show(), "one ok loading");
  assert.equal(seen.length, 2);
});

test("invalidate loads at once when somebody looks", async () => {
  const { cache, show, request, waiting } = setup();
  show();
  await request(0).answer("one");
  cache.subscribe("a", () => {});
  cache.invalidate("a");
  assert.equal(waiting.length, 2);
  assert.equal(show(), "one ok loading");
  await request(1).answer("two");
  assert.equal(show(), "two ok idle");
  assert.equal(waiting.length, 2);
});

test("an answer from before the change is old already", async () => {
  const { cache, show, request, waiting } = setup();
  show();
  const stop = cache.subscribe("a", () => {});
  cache.invalidate("a");
  assert.equal(waiting.length, 1);
  await request(0).answer("before");
  assert.equal(waiting.length, 2);
  assert.equal(show(), "before ok loading");
  await request(1).answer("after");
  assert.equal(show(), "after ok idle");
  stop();
  cache.invalidate("a");
  show();
  cache.invalidate("a");
  await request(2).answer("x");
  assert.equal(waiting.length, 3, "nobody looks at it");
  assert.equal(show(), "x ok loading");
});

test("the same listener twice, and stopping one of them", () => {
  const { cache, show } = setup();
  let calls = 0;
  const listener = () => void calls++;
  const stop = cache.subscribe("a", listener);
  cache.subscribe("a", listener);
  stop();
  stop();
  show();
  assert.equal(calls, 1);
});
