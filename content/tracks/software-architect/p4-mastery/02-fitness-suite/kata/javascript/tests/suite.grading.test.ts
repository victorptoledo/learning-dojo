import assert from "node:assert/strict";
import { test } from "node:test";
import { abstractFiles, scan } from "./gradingGraph.ts";
import { violations } from "../fitness/suite.ts";

test("the suite reports cycles and folders far from the main sequence", () => {
  const graph = new Map([
    ["s/d/user.ts", new Set(["s/c/base.ts", "s/c/rule.ts"])],
    ["s/a/one.ts", new Set(["s/b/two.ts"])],
    ["s/b/two.ts", new Set(["s/a/one.ts"])],
    ["s/c/base.ts", new Set<string>()],
    ["s/c/rule.ts", new Set<string>()],
  ]);
  assert.deepEqual(violations(graph, new Set()), ["cycle: s/a, s/b", "main sequence: s/c D=1.00"]);
});

test("only distances above the limit are reported", () => {
  const files = ["t/a/a1.ts", "t/a/c1.ts", "t/a/c2.ts", "t/a/c3.ts", "t/b/a1.ts", "t/b/c1.ts"];
  const graph = new Map(files.map((file) => [file, new Set<string>()]));
  assert.deepEqual(violations(graph, new Set(["t/a/a1.ts", "t/b/a1.ts"])), ["main sequence: t/a D=0.75"]);
});

test("the real app matches its baseline", () => {
  assert.deepEqual(violations(scan("app"), abstractFiles("app")), ["cycle: app/store, app/web"]);
});
