import assert from "node:assert/strict";
import { test } from "node:test";
import { createShop } from "../shop/app.ts";

test("an order takes stock from the warehouse", () => {
  const shop = createShop([
    {
      sku: "mug",
      name: "Mug",
      description: "A mug",
      priceCents: 800,
      discontinued: false,
      weightGrams: 350,
      binLocation: "A-1",
      stockOnHand: 5,
    },
  ]);
  const order = shop.sales.placeOrder("o-1", "mug", 2);
  assert.deepEqual(order, { orderId: "o-1", sku: "mug", quantity: 2, totalCents: 1600 });
  assert.equal(shop.warehouse.stock("mug"), 3);
});
