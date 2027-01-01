import assert from "node:assert/strict";
import { test } from "node:test";
import { violations } from "../fitness/rules.ts";

/** A graph literal: file to the files it imports. */
function graphOf(entries: Record<string, string[]>): Map<string, Set<string>> {
  return new Map(Object.entries(entries).map(([file, uses]) => [file, new Set(uses)]));
}

test("a clean graph has no violations", () => {
  const graph = graphOf({ "a/domain/order.ts": ["a/domain/line.ts", "node:fs"], "a/infra/table.ts": ["a/domain/order.ts"] });
  assert.deepEqual(violations(graph, "a/domain", ["a/infra"]), []);
});

test("every forbidden use is listed, sorted", () => {
  const graph = graphOf({
    "a/domain/price.ts": ["a/infra/fx.ts", "a/app/checkout.ts"],
    "a/domain/order.ts": ["a/infra/row.ts", "a/domain/line.ts"],
  });
  assert.deepEqual(violations(graph, "a/domain", ["a/infra", "a/app"]), [
    "a/domain/order.ts -> a/infra/row.ts",
    "a/domain/price.ts -> a/app/checkout.ts",
    "a/domain/price.ts -> a/infra/fx.ts",
  ]);
});

test("overlapping forbidden folders list a use once", () => {
  const graph = graphOf({ "a/domain/order.ts": ["a/infra/db/row.ts"] });
  assert.deepEqual(violations(graph, "a/domain", ["a/infra", "a/infra/db"]), ["a/domain/order.ts -> a/infra/db/row.ts"]);
});

test("subfolders of both sides count", () => {
  const graph = graphOf({ "a/domain/pricing/tax.ts": ["a/infra/http/client.ts"] });
  assert.deepEqual(violations(graph, "a/domain", ["a/infra"]), ["a/domain/pricing/tax.ts -> a/infra/http/client.ts"]);
});

test("a folder with a longer name is not a subfolder", () => {
  const graph = graphOf({ "a/domain/order.ts": ["a/infrastructure/row.ts"], "a/domainx/thing.ts": ["a/infra/row.ts"] });
  assert.deepEqual(violations(graph, "a/domain", ["a/infra"]), []);
});

test("files outside the ruled folder may use anything", () => {
  const graph = graphOf({ "a/app.ts": ["a/infra/row.ts", "a/domain/order.ts"], "a/infra/row.ts": ["a/domain/order.ts"] });
  assert.deepEqual(violations(graph, "a/domain", ["a/infra"]), []);
});
