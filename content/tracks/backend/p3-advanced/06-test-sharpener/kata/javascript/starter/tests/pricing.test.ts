import assert from "node:assert/strict";
import { test } from "node:test";
import { total } from "../pricing.ts";

// Your tests. Import `total` from "../pricing.ts".
test("a small order pays shipping", () => {
  assert.equal(total([{ sku: "mug", unitCents: 1_000, quantity: 1 }], null, "STANDARD"), 1_499);
});
