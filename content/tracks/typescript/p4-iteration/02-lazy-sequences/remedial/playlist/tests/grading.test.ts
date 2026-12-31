import assert from "node:assert/strict";
import { test } from "node:test";
import { loop, numbered, takeWhile, unique } from "../playlist.ts";

/** 0, 1, 2, ... that records how much was pulled and whether it was closed. */
function counter(of: (n: number) => number = (n) => n) {
  const state = { pulled: 0, closed: false };
  function* numbers() {
    try {
      for (let n = 0; ; n++) {
        state.pulled++;
        yield of(n);
      }
    } finally {
      state.closed = true;
    }
  }
  return { state, source: numbers() };
}

test("loop goes on forever by default", () => {
  const songs = loop(["a", "b"]);
  const first = Array.from({ length: 5 }, () => songs.next().value);
  assert.deepEqual(first, ["a", "b", "a", "b", "a"]);
});

test("loop of nothing ends", () => {
  assert.deepEqual([...loop([])], []);
  assert.deepEqual([...loop(["a"], 0)], []);
});

test("loop checks its count at the call", () => {
  assert.throws(() => loop(["a"], -1), RangeError);
  assert.throws(() => loop(["a"], Number.NaN), RangeError);
});

test("numbered counts from start", () => {
  assert.deepEqual([...numbered(["a", "b"])], [[1, "a"], [2, "b"]]);
  assert.deepEqual([...numbered(new Set(["x"]), 10)], [[10, "x"]]);
});

test("numbered and unique pull one item at a time", () => {
  for (const helper of [numbered, unique] as const) {
    const { state, source } = counter();
    const result = helper(source);
    assert.equal(state.pulled, 0);
    result.next();
    result.next();
    assert.equal(state.pulled, 2);
  }
});

test("takeWhile stops at the first failure, not after it", () => {
  assert.deepEqual([...takeWhile([1, 2, 9, 1], (n) => n < 5)], [1, 2]);
  assert.deepEqual([...takeWhile([9, 1], (n) => n < 5)], []);
});

test("takeWhile closes its source and pulls nothing more", () => {
  const { state, source } = counter();
  assert.deepEqual([...takeWhile(source, (n) => n < 3)], [0, 1, 2]);
  assert.deepEqual(state, { pulled: 4, closed: true });
});

test("unique works on an endless source", () => {
  const { source } = counter((n) => Math.floor(n / 3));
  assert.deepEqual([...takeWhile(unique(source), (n) => n < 4)], [0, 1, 2, 3]);
});

test("unique keeps the first appearance", () => {
  assert.deepEqual([...unique(["b", "a", "b", "c", "a"])], ["b", "a", "c"]);
  assert.deepEqual([...unique([Number.NaN, Number.NaN, undefined, undefined])], [
    Number.NaN,
    undefined,
  ]);
});
