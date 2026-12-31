import assert from "node:assert/strict";
import { test } from "node:test";
import { placeOrder } from "../shop/app.ts";
import { newOrder } from "../shop/domain/order.ts";
import { OrderTable } from "../shop/infra/orderTable.ts";

test("an order in dollars is stored in euros", () => {
  const table = new OrderTable();
  const order = newOrder("o-1", "USD", [{ sku: "book", quantity: 2, unitPriceCents: 1000 }]);
  assert.equal(placeOrder(table).place(order), 1840);
  assert.deepEqual(table.all(), [{ id: "o-1", lineCount: 1, totalEuroCents: 1840 }]);
});
