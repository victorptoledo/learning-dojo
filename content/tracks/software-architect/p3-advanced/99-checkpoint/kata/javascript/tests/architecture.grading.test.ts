import assert from "node:assert/strict";
import { test } from "node:test";
import { folderDependencies, scan } from "./gradingGraph.ts";

/** The folders of the app that a folder uses, itself excluded. */
function foldersUsedBy(folder: string): string[] {
  const graph = scan("travel");
  assert.ok(graph.has("travel/domain/trip.ts"), "the scan found no travel files");
  const used = [...graph].filter(([file]) => file.startsWith(`travel/${folder}/`)).flatMap(([, imports]) => [...imports]);
  const folders = used.flatMap((file) => /^travel\/(\w+)/.exec(file)?.[1] ?? []);
  return [...new Set(folders)].filter((name) => name !== folder);
}

test("structure: the domain uses nothing else of the app", () => {
  assert.deepEqual(foldersUsedBy("domain"), []);
});

test("structure: the messages know only the domain", () => {
  assert.deepEqual(foldersUsedBy("messaging"), ["domain"]);
});

test("structure: only the composition root knows the adapters", () => {
  for (const folder of ["domain", "messaging", "application"]) {
    assert.ok(!foldersUsedBy(folder).includes("adapters"), `${folder} uses the adapters`);
  }
});

test("structure: the folders have no cycle", () => {
  const folders = folderDependencies(scan("travel"));
  for (const start of folders.keys()) {
    const seen = new Set<string>();
    const todo = [...(folders.get(start) ?? [])];
    for (let next = todo.pop(); next !== undefined; next = todo.pop()) {
      assert.notEqual(next, start, `folder cycle through ${start}`);
      if (!seen.has(next)) todo.push(...(folders.get(next) ?? []));
      seen.add(next);
    }
  }
});
