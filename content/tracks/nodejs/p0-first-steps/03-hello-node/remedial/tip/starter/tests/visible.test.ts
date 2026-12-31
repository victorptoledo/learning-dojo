import assert from "node:assert/strict";
import { test } from "node:test";
import { main } from "../tip.ts";

test("adds ten percent by default", () => {
  const out: string[] = [];
  const code = main(["40"], { stdout: (line) => out.push(line), stderr: () => {} });
  assert.deepEqual(out, ["tip 4.00, total 44.00"]);
  assert.equal(code, 0);
});
