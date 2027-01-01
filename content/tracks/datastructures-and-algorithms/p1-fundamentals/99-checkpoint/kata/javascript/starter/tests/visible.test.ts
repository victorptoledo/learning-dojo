import assert from "node:assert/strict";
import { test } from "node:test";
import { EventWindow } from "../eventWindow.ts";

test("the example of the README", () => {
  const window = new EventWindow(1_000);
  window.record(100, "ada", 30);
  window.record(400, "bob", 90);
  window.record(900, "ada", 50);
  assert.equal(window.count, 3);
  assert.equal(window.distinctUsers, 2);
  assert.equal(window.maxLatency, 90);
  window.advanceTo(1_400);
  assert.equal(window.count, 1);
  assert.equal(window.maxLatency, 50);
});
