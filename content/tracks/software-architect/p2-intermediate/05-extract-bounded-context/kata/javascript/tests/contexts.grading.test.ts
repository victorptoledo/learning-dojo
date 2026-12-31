import assert from "node:assert/strict";
import { test } from "node:test";
import { scan } from "./gradingGraph.ts";

function uses(from: string, forbidden: RegExp): string[] {
  const graph = scan("shop");
  assert.ok(graph.has("shop/sales/salesService.ts"), "the scan found no shop files");
  return [...graph]
    .filter(([file]) => file.startsWith(from))
    .flatMap(([file, imports]) => [...imports].filter((used) => forbidden.test(used)).map((used) => `${file} -> ${used}`));
}

test("structure: sales uses only the warehouse api", () => {
  assert.deepEqual(uses("shop/sales/", /^shop\/(catalog\/|warehouse\/(?!api\/))/), []);
});

test("structure: the warehouse uses neither sales nor the legacy catalog", () => {
  assert.deepEqual(uses("shop/warehouse/", /^shop\/(catalog|sales)\//), []);
});
