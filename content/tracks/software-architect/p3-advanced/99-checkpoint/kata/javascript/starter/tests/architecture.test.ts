import assert from "node:assert/strict";
import { test } from "node:test";
import { scan } from "../fitness/importGraph.ts";

/** The imports in the travel app from one folder to another. */
function uses(from: string, to: string): string[] {
  return [...scan("travel")]
    .filter(([file]) => file.startsWith(from))
    .flatMap(([file, imports]) => [...imports].filter((used) => used.startsWith(to)).map((used) => `${file} -> ${used}`));
}

test("structure: the domain does not know the messages", () => {
  assert.deepEqual(uses("travel/domain/", "travel/messaging/"), []);
});

test("structure: the saga does not know the adapters", () => {
  assert.deepEqual(uses("travel/application/", "travel/adapters/"), []);
});
