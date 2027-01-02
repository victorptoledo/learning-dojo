import assert from "node:assert/strict";
import { test } from "node:test";
import { compile } from "../compiler.ts";
import { run } from "../vm.ts";

test("multiplication is emitted before addition", () => {
  assert.deepEqual(compile("print 1 + 2 * 3"), [
    { op: "PUSH", value: 1n },
    { op: "PUSH", value: 2n },
    { op: "PUSH", value: 3n },
    { op: "MUL" },
    { op: "ADD" },
    { op: "PRINT" },
  ]);
});

test("a loop prints its counter", () => {
  const program = `
    let i = 0
    while i < 3 {
      print i
      i = i + 1
    }
  `;
  assert.deepEqual(run(compile(program)), [0n, 1n, 2n]);
});
