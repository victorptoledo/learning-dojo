import assert from "node:assert/strict";
import { test } from "node:test";
import { scan } from "../fitness/importGraph.ts";
import { violations } from "../fitness/rules.ts";

test("structure: the domain uses nothing from application or infra", () => {
  assert.deepEqual(violations(scan("shop"), "shop/domain", ["shop/application", "shop/infra"]), []);
});

test("a rule finds uses of a subfolder", () => {
  const graph = new Map([
    ["a/domain/order.ts", new Set(["a/infra/db/row.ts", "node:fs"])],
    ["a/infra/db/row.ts", new Set<string>()],
  ]);
  assert.deepEqual(violations(graph, "a/domain", ["a/infra"]), ["a/domain/order.ts -> a/infra/db/row.ts"]);
});
