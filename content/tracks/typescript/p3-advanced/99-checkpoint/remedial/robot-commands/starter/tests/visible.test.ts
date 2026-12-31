import assert from "node:assert/strict";
import { test } from "node:test";
import { run } from "../robot.ts";
import { checksum } from "../vendor/checksum.js";

test("runs a turn", () => {
  const text = '{"type":"turn","direction":"left"}';
  const result = run(`${text}#${checksum(text)}`, {
    move: () => "moved",
    turn: (command) => `turned ${command.direction}`,
    say: () => "said",
  });
  assert.deepEqual(result, { status: "done", reply: "turned left" });
});
