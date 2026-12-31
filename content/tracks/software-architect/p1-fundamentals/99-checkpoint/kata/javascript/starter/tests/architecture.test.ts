import assert from "node:assert/strict";
import { test } from "node:test";
import { scan } from "../fitness/importGraph.ts";
import { violations } from "../fitness/hexagonalRules.ts";

test("structure: the library keeps the dependency rule", () => {
  assert.deepEqual(violations(scan("library"), "library"), []);
});
