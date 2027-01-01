import assert from "node:assert/strict";
import { test } from "node:test";
import { createStore } from "../store/app.ts";

test("a light order goes as a letter", () => {
  const store = createStore([{ sku: "pen", title: "Pen", priceCents: 150, weightGrams: 20, supplierCode: "S-1" }]);
  assert.deepEqual(store.orders.place("o-1", new Map([["pen", 3]])), {
    orderId: "o-1",
    goodsCents: 450,
    carrier: "letter",
    shippingCents: 450,
  });
});
