import assert from "node:assert/strict";
import { test } from "node:test";
import { check } from "../contract.ts";

test("a field with a new name", () => {
  assert.deepEqual(check({ fields: { userName: "string" } }, { name: "Ada" }), ["userName: missing"]);
  assert.deepEqual(check({ fields: { userName: "string" } }, { name: "Ada", userName: "Ada" }), []);
});
