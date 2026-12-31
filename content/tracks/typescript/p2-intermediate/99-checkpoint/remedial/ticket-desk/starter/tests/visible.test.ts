import assert from "node:assert/strict";
import { test } from "node:test";
import { isLate } from "../tickets.ts";

test("an urgent ticket is late after two hours", () => {
  assert.equal(isLate({ id: "t1", priority: "urgent", waitedHours: 3 }), true);
});
