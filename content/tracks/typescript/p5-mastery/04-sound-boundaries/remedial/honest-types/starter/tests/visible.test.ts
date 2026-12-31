import assert from "node:assert/strict";
import { test } from "node:test";
import { formatAll, readNumbers } from "@dojo/sound";

test("formats every value", () => {
  assert.deepEqual(formatAll([1, 2], { format: (n) => `#${n}` }), ["#1", "#2"]);
});

test("readNumbers refuses a list of strings", () => {
  assert.throws(() => readNumbers('["1"]'), TypeError);
});
