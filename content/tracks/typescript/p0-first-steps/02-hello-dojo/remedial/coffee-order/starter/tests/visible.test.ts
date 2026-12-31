import assert from "node:assert/strict";
import { test } from "node:test";
import { coffee } from "../coffee.ts";

test("orders the size it is given", () => {
  assert.equal(coffee("large"), "One large coffee, please.");
});
