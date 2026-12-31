import assert from "node:assert/strict";
import { test } from "node:test";
import { readFileSync } from "node:fs";
import { ratchet } from "../fitness/ratchet.ts";
import { violations } from "../fitness/suite.ts";
import { abstractFiles, scan } from "./gradingGraph.ts";

test("the app adds no new violations", () => {
  const text = readFileSync(new URL("../fitness-baseline.txt", import.meta.url), "utf8");
  const baseline = new Set(text.split(/\r?\n/).filter((line) => line.trim() !== ""));
  const current = new Set(violations(scan("app"), abstractFiles("app")));
  const { newViolations, fixed } = ratchet(baseline, current);
  assert.deepEqual(newViolations, [], "new violations");
  assert.deepEqual(fixed, [], "remove these from the baseline");
});
