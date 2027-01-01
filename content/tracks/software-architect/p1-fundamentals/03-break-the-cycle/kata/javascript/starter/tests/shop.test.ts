import assert from "node:assert/strict";
import { test } from "node:test";
import { createShop } from "../shop/app.ts";

test("an order is invoiced and then paid", () => {
  const shop = createShop();
  const order = shop.orders.place("o-1", "ada", [{ sku: "book", quantity: 2, unitPriceCents: 1000 }]);
  assert.equal(order.invoiceId, "INV-1");
  assert.deepEqual(shop.invoices.find("INV-1"), {
    id: "INV-1",
    orderId: "o-1",
    customer: "ada",
    netCents: 2000,
    vatCents: 400,
  });
  assert.equal(order.status, "INVOICED");
  shop.payments.recordPayment("INV-1", 2400);
  assert.equal(order.status, "PAID");
});
