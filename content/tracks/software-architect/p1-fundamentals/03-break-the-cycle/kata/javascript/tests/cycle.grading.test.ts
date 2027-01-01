import assert from "node:assert/strict";
import { test } from "node:test";
import { folderDependencies, scan } from "./gradingGraph.ts";
import { InvoiceService } from "../shop/billing/invoiceService.ts";
import type { PaymentListener } from "../shop/billing/paymentListener.ts";
import { PaymentService } from "../shop/billing/paymentService.ts";

const FOLDERS = folderDependencies(scan("shop"));

test("structure: billing uses nothing in orders", () => {
  const billing = FOLDERS.get("shop/billing");
  assert.ok(billing, "the scan found no billing files");
  assert.ok(!billing.has("shop/orders"), "billing still uses orders");
});

test("orders still use billing", () => {
  assert.ok(FOLDERS.get("shop/orders")?.has("shop/billing"), "keep the direction orders -> billing");
});

test("structure: no folder reaches itself", () => {
  for (const [start, uses] of FOLDERS) {
    const seen = new Set<string>();
    const todo = [...uses];
    for (let next = todo.pop(); next !== undefined; next = todo.pop()) {
      assert.notEqual(next, start, `cycle through ${start}`);
      if (seen.has(next)) continue;
      seen.add(next);
      todo.push(...(FOLDERS.get(next) ?? []));
    }
  }
});

test("billing works with any listener", () => {
  const told: string[] = [];
  const listener: PaymentListener = { invoicePaid: (orderId) => void told.push(orderId) };
  const invoices = new InvoiceService();
  const payments = new PaymentService(invoices, listener);
  invoices.invoice({ orderId: "o-9", customer: "bob", netCents: 1000 });
  payments.recordPayment("INV-1", 1200);
  assert.deepEqual(told, ["o-9"]);
});
