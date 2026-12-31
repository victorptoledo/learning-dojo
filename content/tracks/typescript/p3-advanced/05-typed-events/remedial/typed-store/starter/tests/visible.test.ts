import assert from "node:assert/strict";
import { test } from "node:test";
import { TypedStore } from "../store.ts";

test("set changes what get returns", () => {
  const store = new TypedStore({ name: "Ada", score: 0 });
  store.set("score", 10);
  assert.equal(store.get("score"), 10);
  assert.equal(store.get("name"), "Ada");
});
