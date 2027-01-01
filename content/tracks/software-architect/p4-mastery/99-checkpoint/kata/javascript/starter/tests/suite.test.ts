import assert from "node:assert/strict";
import { test } from "node:test";
import { readFileSync } from "node:fs";
import { violations } from "../fitness/architectureRules.ts";
import { scan } from "./gradingGraph.ts";

/** The ratchet: the build fails on a new violation and asks you to drop the fixed ones. */
function baseline(): string[] {
  const text = readFileSync(new URL("../fitness-baseline.txt", import.meta.url), "utf8");
  return text.split(/\r?\n/).filter((line) => line.trim() !== "");
}

test("no new violations", () => {
  const added = violations(scan("shop")).filter((line) => !baseline().includes(line));
  assert.deepEqual(added, [], "new violations: fix them, do not add them to the baseline");
});

test("the baseline has no fixed violations", () => {
  const current = violations(scan("shop"));
  const fixed = baseline().filter((line) => !current.includes(line));
  assert.deepEqual(fixed, [], "fixed violations: remove them, so they cannot come back");
});
