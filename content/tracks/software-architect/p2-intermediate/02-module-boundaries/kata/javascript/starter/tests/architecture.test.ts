import assert from "node:assert/strict";
import { test } from "node:test";
import { scan } from "../fitness/importGraph.ts";
import { violations } from "../fitness/moduleRules.ts";

test("structure: modules talk only through their apis", () => {
  assert.deepEqual(violations(scan("store"), "store", ["catalog", "orders", "shipping"]), []);
});
