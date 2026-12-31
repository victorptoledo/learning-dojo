import assert from "node:assert/strict";
import { test } from "node:test";
import { coffee, main } from "../coffee.ts";

function run(argv: string[]) {
  const lines: string[] = [];
  const code = main(argv, (line) => lines.push(line));
  return { code, lines };
}

test("a missing or blank size is medium", () => {
  assert.equal(coffee(), "One medium coffee, please.");
  assert.equal(coffee("   "), "One medium coffee, please.");
});

test("the size is trimmed and in lower case", () => {
  assert.equal(coffee(" LARGE "), "One large coffee, please.");
});

test("milk is an option", () => {
  assert.equal(coffee("small", { milk: true }), "One small coffee with milk, please.");
  assert.equal(coffee("small", { milk: false }), "One small coffee, please.");
  assert.equal(coffee(undefined, { milk: true }), "One medium coffee with milk, please.");
});

test("main prints one order per size", () => {
  assert.deepEqual(run(["small", "large"]), {
    code: 0,
    lines: ["One small coffee, please.", "One large coffee, please."],
  });
});

test("--milk can be anywhere", () => {
  const expected = { code: 0, lines: ["One small coffee with milk, please."] };
  assert.deepEqual(run(["--milk", "small"]), expected);
  assert.deepEqual(run(["small", "--milk"]), expected);
});

test("main without sizes prints nothing and returns 1", () => {
  assert.deepEqual(run([]), { code: 1, lines: [] });
  assert.deepEqual(run(["--milk"]), { code: 1, lines: [] });
});
