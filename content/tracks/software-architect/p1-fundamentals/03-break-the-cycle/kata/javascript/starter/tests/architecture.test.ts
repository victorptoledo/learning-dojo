import assert from "node:assert/strict";
import { test } from "node:test";
import { folderDependencies, scan } from "../fitness/importGraph.ts";

test("structure: billing does not use orders", () => {
  const folders = folderDependencies(scan("shop"));
  console.log(folders);
  assert.ok(!folders.get("shop/billing")?.has("shop/orders"), "billing still uses orders");
});
