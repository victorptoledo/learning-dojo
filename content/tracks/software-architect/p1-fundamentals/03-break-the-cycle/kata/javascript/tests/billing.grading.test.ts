import assert from "node:assert/strict";
import { test } from "node:test";
import { createShop } from "../shop/app.ts";
import { InvoiceService } from "../shop/billing/invoiceService.ts";
import type { OrderLine } from "../shop/orders/order.ts";

const PEN: OrderLine = { sku: "pen", quantity: 1, unitPriceCents: 500 };

test("invoices are numbered and taxed half up", () => {
  const invoices = new InvoiceService();
  const vat = [1002, 1003, 1].map((netCents) => invoices.invoice({ orderId: "a", customer: "x", netCents }).vatCents);
  assert.deepEqual(vat, [200, 201, 0]);
  assert.deepEqual(invoices.all().map((invoice) => invoice.id), ["INV-1", "INV-2", "INV-3"]);
  assert.deepEqual(invoices.find("INV-3"), { id: "INV-3", orderId: "a", customer: "x", netCents: 1, vatCents: 0 });
});

test("placing an order invoices the sum of its lines", () => {
  const shop = createShop();
  const order = shop.orders.place("o-1", "ada", [
    { sku: "pen", quantity: 3, unitPriceCents: 150 },
    { sku: "ink", quantity: 2, unitPriceCents: 275 },
  ]);
  assert.deepEqual([order.status, order.invoiceId], ["INVOICED", "INV-1"]);
  assert.deepEqual(shop.invoices.all(), [
    { id: "INV-1", orderId: "o-1", customer: "ada", netCents: 1000, vatCents: 200 },
  ]);
});

test("a full payment marks its own order paid", () => {
  const shop = createShop();
  const first = shop.orders.place("o-1", "ada", [PEN]);
  const second = shop.orders.place("o-2", "bob", [{ sku: "map", quantity: 1, unitPriceCents: 800 }]);
  shop.payments.recordPayment("INV-2", 960);
  assert.equal(first.status, "INVOICED");
  assert.equal(second.status, "PAID");
  assert.equal(shop.orderRepository.get("o-2"), second);
});

test("a wrong amount is rejected and changes nothing", () => {
  const shop = createShop();
  const order = shop.orders.place("o-1", "ada", [PEN]);
  assert.throws(() => shop.payments.recordPayment("INV-1", 500), RangeError);
  assert.equal(order.status, "INVOICED");
  shop.payments.recordPayment("INV-1", 600);
  assert.equal(order.status, "PAID");
});

test("unknown and repeated payments are rejected", () => {
  const shop = createShop();
  shop.orders.place("o-1", "ada", [PEN]);
  assert.throws(() => shop.payments.recordPayment("INV-9", 600), RangeError);
  shop.payments.recordPayment("INV-1", 600);
  assert.throws(
    () => shop.payments.recordPayment("INV-1", 600),
    (error) => error instanceof Error && !(error instanceof RangeError),
  );
});

test("a duplicate order is rejected before invoicing", () => {
  const shop = createShop();
  shop.orders.place("o-1", "ada", [PEN]);
  assert.throws(() => shop.orders.place("o-1", "ada", [PEN]), RangeError);
  assert.equal(shop.invoices.all().length, 1);
});
