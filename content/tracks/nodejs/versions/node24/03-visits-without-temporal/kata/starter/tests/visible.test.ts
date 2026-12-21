import assert from "node:assert/strict";
import { test } from "node:test";
import { addDays } from "../visits.ts";

test("adds a day across a leap day", () => {
  assert.equal(addDays("2024-02-28", 1), "2024-02-29");
});
