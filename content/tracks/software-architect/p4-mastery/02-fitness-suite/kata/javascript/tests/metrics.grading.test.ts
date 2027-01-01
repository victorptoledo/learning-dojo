import assert from "node:assert/strict";
import { test } from "node:test";
import type { FolderMetrics } from "../fitness/folderMetrics.ts";
import { measure } from "../fitness/metrics.ts";
import type { ImportGraph } from "./gradingGraph.ts";

function graphOf(files: Record<string, string[]>): ImportGraph {
  return new Map(Object.entries(files).map(([file, imports]) => [file, new Set(imports)]));
}

function assertMetrics(actual: FolderMetrics | undefined, ca: number, ce: number, i: number, a: number, d: number): void {
  assert.ok(actual, "a folder has no metrics");
  const { folder, afferent, efferent, instability, abstractness, distance } = actual;
  assert.deepEqual([afferent, efferent], [ca, ce], `Ca and Ce of ${folder}`);
  for (const [name, found, want] of [["I", instability, i], ["A", abstractness, a], ["D", distance, d]] as const) {
    assert.ok(Math.abs(found - want) < 1e-9, `${name} of ${folder} is ${found}, expected ${want}`);
  }
}

test("martin's metrics for three folders", () => {
  const graph = graphOf({
    "p/web/controller.ts": ["p/core/service.ts", "p/api/port.ts"],
    "p/api/port.ts": ["node:events"],
    "p/api/value.ts": [],
    "p/core/service.ts": ["p/api/port.ts", "p/api/value.ts", "node:util", "ambient"],
    "p/core/helper.ts": ["p/api/value.ts"],
  });
  const metrics = measure(graph, new Set(["p/api/port.ts"]));
  assert.deepEqual([...metrics.keys()], ["p/api", "p/core", "p/web"]);
  assertMetrics(metrics.get("p/api"), 3, 0, 0, 0.5, 0.5);
  assertMetrics(metrics.get("p/core"), 1, 2, 2 / 3, 0, 1 / 3);
  assertMetrics(metrics.get("p/web"), 0, 2, 1, 0, 0);
});

test("an isolated folder has zero instability", () => {
  const metrics = measure(graphOf({ "q/alone/thing.ts": ["node:fs"] }), new Set());
  assertMetrics(metrics.get("q/alone"), 0, 0, 0, 0, 1);
});

test("each file counts once, however many uses it has", () => {
  const graph = graphOf({
    "r/a/one.ts": ["r/b/x.ts", "r/b/y.ts"],
    "r/a/two.ts": ["r/b/x.ts"],
    "r/b/x.ts": [],
    "r/b/y.ts": [],
  });
  const metrics = measure(graph, new Set(["r/b/x.ts", "r/b/y.ts"]));
  assertMetrics(metrics.get("r/a"), 0, 2, 1, 0, 0);
  assertMetrics(metrics.get("r/b"), 2, 0, 0, 1, 0);
});
