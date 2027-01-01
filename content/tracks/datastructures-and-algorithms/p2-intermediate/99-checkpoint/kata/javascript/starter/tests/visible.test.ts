import assert from "node:assert/strict";
import { test } from "node:test";
import { BuildPlanner } from "../buildPlanner.ts";

test("the example of the README", () => {
  const plan = new BuildPlanner();
  plan.addTask("compile", 30);
  plan.addTask("test", 60, ["compile"]);
  plan.addTask("docs", 20, ["compile"]);
  plan.addTask("package", 10, ["test", "docs"]);
  assert.deepEqual(plan.order(), ["compile", "docs", "test", "package"]);
  assert.equal(plan.earliestFinish("test"), 90);
  assert.equal(plan.totalTime(), 100);
  assert.deepEqual(plan.criticalPath(), ["compile", "test", "package"]);
  assert.deepEqual(plan.affectedBy("compile"), ["docs", "package", "test"]);
  assert.equal(plan.findCycle(), undefined);
});
