import assert from "node:assert/strict";
import { test } from "node:test";
import { withResources } from "../cleanup.ts";

test("cleanups run after fn, last one first", async () => {
  const log: string[] = [];
  const result = await withResources(async (defer) => {
    defer(() => log.push("first"));
    defer(() => log.push("second"));
    log.push("body");
    return 42;
  });
  assert.equal(result, 42);
  assert.deepEqual(log, ["body", "second", "first"]);
});
