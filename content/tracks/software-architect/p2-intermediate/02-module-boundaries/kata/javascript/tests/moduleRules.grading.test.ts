import assert from "node:assert/strict";
import { test } from "node:test";
import { violations } from "../fitness/moduleRules.ts";

/** A graph literal: file to the files it imports. */
function graphOf(entries: Record<string, string[]>): Map<string, Set<string>> {
  return new Map(Object.entries(entries).map(([file, uses]) => [file, new Set(uses)]));
}

test("uses of another module's api are allowed", () => {
  const graph = graphOf({
    "r/a/internal/service.ts": ["r/b/api/port.ts", "r/b/api/model/view.ts", "r/a/internal/table.ts"],
    "r/b/internal/impl.ts": ["r/b/api/port.ts", "r/b/internal/table.ts"],
  });
  assert.deepEqual(violations(graph, "r", ["a", "b"]), []);
});

test("uses of another module's internals are violations", () => {
  const graph = graphOf({
    "r/a/internal/service.ts": ["r/b/internal/table.ts", "r/b/facade.ts"],
    "r/b/api/port.ts": ["r/a/internal/thing.ts"],
  });
  assert.deepEqual(violations(graph, "r", ["a", "b"]), [
    "r/a/internal/service.ts -> r/b/facade.ts",
    "r/a/internal/service.ts -> r/b/internal/table.ts",
    "r/b/api/port.ts -> r/a/internal/thing.ts",
  ]);
});

test("an api must not expose its own internals", () => {
  const graph = graphOf({
    "r/a/api/view.ts": ["r/a/internal/row.ts", "r/a/api/other.ts"],
    "r/a/internal/row.ts": ["r/a/api/view.ts"],
  });
  assert.deepEqual(violations(graph, "r", ["a", "b"]), ["r/a/api/view.ts -> r/a/internal/row.ts"]);
});

test("uses outside the modules are not checked", () => {
  const graph = graphOf({
    "r/app.ts": ["r/a/internal/service.ts", "r/b/internal/impl.ts"],
    "r/a/internal/service.ts": ["r/app.ts", "node:fs", "r/shared/money.ts"],
    "r/shared/money.ts": ["r/b/internal/impl.ts"],
  });
  assert.deepEqual(violations(graph, "r", ["a", "b"]), []);
});

test("modules with similar names are different modules", () => {
  const graph = graphOf({ "r/a/internal/service.ts": ["r/ab/internal/thing.ts", "r/b/apix/thing.ts"] });
  assert.deepEqual(violations(graph, "r", ["a", "b", "ab"]), [
    "r/a/internal/service.ts -> r/ab/internal/thing.ts",
    "r/a/internal/service.ts -> r/b/apix/thing.ts",
  ]);
});
