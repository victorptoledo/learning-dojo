import assert from "node:assert/strict";
import { test } from "node:test";
import { prop } from "../lookup.ts";

test("prop reads a property", () => {
  assert.equal(prop({ name: "Ada", age: 36 }, "age"), 36);
});
