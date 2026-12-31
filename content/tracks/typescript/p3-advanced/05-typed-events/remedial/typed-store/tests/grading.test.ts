import assert from "node:assert/strict";
import { test } from "node:test";
import { TypedStore } from "../store.ts";

const create = () => new TypedStore({ name: "Ada", score: 0 });

test("a watcher gets the new and the old value", () => {
  const store = create();
  const seen: unknown[] = [];
  store.watch("score", (value, previous) => seen.push([value, previous]));
  store.set("score", 5);
  store.set("score", 8);
  assert.deepEqual(seen, [[5, 0], [8, 5]]);
});

test("the store already has the new value when a watcher runs", () => {
  const store = create();
  let read: unknown;
  store.watch("score", () => {
    read = store.get("score");
  });
  store.set("score", 5);
  assert.equal(read, 5);
});

test("only the watchers of the key are called, in order", () => {
  const store = create();
  const calls: string[] = [];
  store.watch("score", () => calls.push("first"));
  store.watch("name", () => calls.push("name"));
  store.watch("score", () => calls.push("second"));
  store.set("score", 1);
  assert.deepEqual(calls, ["first", "second"]);
});

test("the same value is not a change", () => {
  const store = new TypedStore({ ratio: Number.NaN });
  let calls = 0;
  store.watch("ratio", () => calls++);
  store.set("ratio", Number.NaN);
  assert.equal(calls, 0);
  store.set("ratio", 1);
  assert.equal(calls, 1);
});

test("the returned function stops one watcher", () => {
  const store = create();
  const calls: string[] = [];
  const stop = store.watch("score", () => calls.push("a"));
  store.watch("score", () => calls.push("b"));
  stop();
  stop();
  store.set("score", 1);
  assert.deepEqual(calls, ["b"]);
});

test("the store keeps its own copy", () => {
  const initial = { score: 1 };
  const store = new TypedStore(initial);
  initial.score = 99;
  assert.equal(store.get("score"), 1);
  store.set("score", 2);
  assert.equal(initial.score, 99);
});
