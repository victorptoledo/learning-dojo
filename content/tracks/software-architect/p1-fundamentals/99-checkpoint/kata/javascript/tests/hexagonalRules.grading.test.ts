import assert from "node:assert/strict";
import { test } from "node:test";
import { violations } from "../fitness/hexagonalRules.ts";

/** A graph literal: file to the files it imports. */
function graphOf(entries: Record<string, string[]>): Map<string, Set<string>> {
  return new Map(Object.entries(entries).map(([file, uses]) => [file, new Set(uses)]));
}

test("a clean hexagon has no violations", () => {
  const graph = graphOf({
    "a/domain/loan.ts": ["node:util"],
    "a/domain/ports.ts": ["a/domain/loan.ts"],
    "a/application/borrow.ts": ["a/domain/ports.ts"],
    "a/adapters/memLoans.ts": ["a/domain/ports.ts", "ambient"],
    "a/app.ts": ["a/adapters/memLoans.ts", "a/application/borrow.ts", "ambient"],
  });
  assert.deepEqual(violations(graph, "a"), []);
});

test("the domain uses neither the application nor the outer ring", () => {
  const graph = graphOf({
    "a/domain/policy.ts": ["a/application/borrow.ts", "a/adapters/db/memLoans.ts", "a/app.ts", "a/domain/loan.ts"],
  });
  assert.deepEqual(violations(graph, "a"), [
    "a/domain/policy.ts -> a/adapters/db/memLoans.ts",
    "a/domain/policy.ts -> a/app.ts",
    "a/domain/policy.ts -> a/application/borrow.ts",
  ]);
});

test("the application uses no adapter and not the composition root", () => {
  const graph = graphOf({
    "a/application/borrow.ts": ["a/adapters/console.ts", "a/library.ts", "a/domain/loan.ts"],
    "a/application/sub/giveBack.ts": ["a/adapters/memLoans.ts"],
  });
  assert.deepEqual(violations(graph, "a"), [
    "a/application/borrow.ts -> a/adapters/console.ts",
    "a/application/borrow.ts -> a/library.ts",
    "a/application/sub/giveBack.ts -> a/adapters/memLoans.ts",
  ]);
});

test("the core does not touch the console or the clock", () => {
  const graph = graphOf({
    "a/domain/policy.ts": ["ambient"],
    "a/application/borrow.ts": ["ambient", "node:util"],
    "a/app.ts": ["ambient"],
  });
  assert.deepEqual(violations(graph, "a"), ["a/application/borrow.ts -> ambient", "a/domain/policy.ts -> ambient"]);
});

test("only files directly in the root are the composition root", () => {
  const graph = graphOf({
    "a/application/borrow.ts": ["a/domain/loan.ts", "a/domainextra/thing.ts", "b/other.ts"],
    "a/domain/loan.ts": ["a/domain/sub/money.ts"],
  });
  assert.deepEqual(violations(graph, "a"), []);
});
