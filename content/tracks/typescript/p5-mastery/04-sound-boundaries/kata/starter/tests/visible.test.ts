import assert from "node:assert/strict";
import { test } from "node:test";
import { collect, drain, fromArray, parseJson } from "@dojo/sound";

test("drain moves every value and counts them", () => {
  const sink = collect<number>();
  assert.equal(drain(fromArray([1, 2, 3]), sink), 3);
  assert.deepEqual(sink.items, [1, 2, 3]);
});

test("parseJson rejects a value its guard does not accept", () => {
  const isNumber = (value: unknown): value is number => typeof value === "number";
  assert.throws(() => parseJson('"forty-two"', isNumber), TypeError);
});
