import assert from "node:assert/strict";
import { test } from "node:test";
import { scan } from "../fitness/importGraph.ts";

/** The imports in the shop from one folder to another. */
function uses(from: string, to: string): string[] {
  return [...scan("shop")]
    .filter(([file]) => file.startsWith(from))
    .flatMap(([file, imports]) => [...imports].filter((used) => used.startsWith(to)).map((used) => `${file} -> ${used}`));
}

test("structure: no context uses the legacy catalog", () => {
  assert.deepEqual(uses("shop/sales/", "shop/catalog/"), []);
  assert.deepEqual(uses("shop/warehouse/", "shop/catalog/"), []);
});

test("structure: the warehouse knows nothing of sales", () => {
  assert.deepEqual(uses("shop/warehouse/", "shop/sales/"), []);
});
