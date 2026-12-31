import assert from "node:assert/strict";
import { test } from "node:test";
import { main, tip, USAGE } from "../tip.ts";

function run(...argv: string[]) {
  const out: string[] = [];
  const err: string[] = [];
  const code = main(argv, { stdout: (line) => out.push(line), stderr: (line) => err.push(line) });
  return { code, out, err };
}

test("tip rounds to cents", () => {
  assert.deepEqual(tip(42.5, 15), { tip: 6.38, total: 48.88 });
  assert.deepEqual(tip(10, 0), { tip: 0, total: 10 });
});

test("takes the percent as a long and a short option", () => {
  assert.deepEqual(run("--percent", "15", "42.50"), { code: 0, out: ["tip 6.38, total 48.88"], err: [] });
  assert.deepEqual(run("20", "-p", "50").out, ["tip 10.00, total 30.00"]);
});

test("refuses what is not an amount", () => {
  for (const text of ["soup", "0", "", "Infinity"]) {
    assert.deepEqual(run(text), { code: 2, out: [], err: [`error: not an amount: ${text}`] });
  }
});

test("refuses what is not a percent", () => {
  for (const text of ["ten", "101", ""]) {
    assert.deepEqual(run("--percent", text, "40"), { code: 2, out: [], err: [`error: not a percent: ${text}`] });
  }
});

test("prints the usage when the arguments are wrong", () => {
  for (const argv of [[], ["40", "50"], ["--loud", "40"]]) {
    assert.deepEqual(run(...argv), { code: 2, out: [], err: [USAGE] });
  }
});
