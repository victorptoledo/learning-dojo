import assert from "node:assert/strict";
import { beforeEach, test } from "node:test";
import { createCache, type Cache } from "../cache.ts";

let time = 0;
let calls: string[] = [];
let answers: PromiseWithResolvers<string>[] = [];
let cache: Cache<string>;

beforeEach(() => {
  time = 0;
  calls = [];
  answers = [];
  cache = createCache(
    (key) => {
      calls.push(key);
      const answer = Promise.withResolvers<string>();
      answers.push(answer);
      return answer.promise;
    },
    { ttlMs: 100, maxEntries: 2, now: () => time },
  );
});

/** Gets a key whose load answers with this value. */
async function store(key: string, value: string): Promise<void> {
  const pending = cache.get(key);
  await Promise.resolve();
  answers.at(-1)!.resolve(value);
  assert.equal(await pending, value);
}

test("concurrent calls for one key share one load", async () => {
  const waiting = [cache.get("a"), cache.get("a"), cache.get("a")];
  await Promise.resolve();
  assert.deepEqual(calls, ["a"]);
  answers[0]!.resolve("one");
  assert.deepEqual(await Promise.all(waiting), ["one", "one", "one"]);
});

test("different keys do not wait for each other", async () => {
  const slow = cache.get("slow");
  await store("fast", "f");
  answers[0]!.resolve("s");
  assert.equal(await slow, "s");
});

test("the time counts from the arrival, and ends at ttlMs", async () => {
  const pending = cache.get("a");
  await Promise.resolve();
  time = 80;
  answers[0]!.resolve("one");
  await pending;
  time = 179;
  assert.equal(await cache.get("a"), "one");
  assert.equal(calls.length, 1);
  time = 180;
  await store("a", "two");
  assert.equal(calls.length, 2);
});

test("everybody gets the error, and the next get tries again", async () => {
  const waiting = [cache.get("a"), cache.get("a")];
  await Promise.resolve();
  answers[0]!.reject(new Error("bank closed"));
  for (const call of waiting) await assert.rejects(call, /bank closed/);
  await store("a", "one");
  assert.deepEqual(calls, ["a", "a"]);
});

test("the value that arrived first makes room", async () => {
  await store("a", "1");
  await store("b", "2");
  assert.equal(await cache.get("a"), "1");
  await store("c", "3");
  assert.equal(await cache.get("b"), "2");
  assert.equal(await cache.get("c"), "3");
  assert.deepEqual(calls, ["a", "b", "c"]);
  await store("a", "4");
  assert.deepEqual(calls, ["a", "b", "c", "a"]);
});

test("a refreshed value is new again", async () => {
  await store("a", "1");
  time = 50;
  await store("b", "2");
  time = 100;
  await store("a", "3");
  await store("c", "4");
  assert.equal(await cache.get("a"), "3");
  assert.deepEqual(calls, ["a", "b", "a", "c"]);
});
