import assert from "node:assert/strict";
import { test } from "node:test";
import { firstOk } from "../mirrors.ts";

test("falls back to the second source", async () => {
  const result = await firstOk([
    () => Promise.reject(new Error("down")),
    () => Promise.resolve("file"),
  ]);
  assert.equal(result, "file");
});
