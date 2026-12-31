import assert from "node:assert/strict";
import { DatabaseSync } from "node:sqlite";
import { test } from "node:test";
import { ApiKeys, createSchema } from "../keys.ts";

test("a new key belongs to its owner", () => {
  const db = new DatabaseSync(":memory:");
  createSchema(db);
  const keys = new ApiKeys(db);
  const key = keys.issue("billing");
  assert.match(key, /^dojo_[0-9a-f]{16}_[0-9a-f]{64}$/);
  assert.equal(keys.check(key), "billing");
});
