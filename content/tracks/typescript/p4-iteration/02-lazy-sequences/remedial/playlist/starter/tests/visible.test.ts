import assert from "node:assert/strict";
import { test } from "node:test";
import { loop } from "../playlist.ts";

test("loop repeats the items", () => {
  assert.deepEqual([...loop(["a", "b"], 2)], ["a", "b", "a", "b"]);
});
