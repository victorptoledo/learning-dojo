# Break the Cycle (TypeScript)

The shop has two folders, and they depend on each other:

```text
shop/orders  ──── OrderService calls InvoiceService ───▶  shop/billing
shop/orders  ◀─── InvoiceService reads Order ──────────  shop/billing
shop/orders  ◀─── PaymentService marks it paid ────────  shop/billing
```

TypeScript does not complain: no single file imports itself in a circle, and Node.js would
accept it even if one did. Run the architecture test: `folderDependencies` shows the cycle.
Your job is to keep **`orders -> billing`** and remove every use of orders from billing, so
billing could become a library (or a service) of its own.

## The target design

| Type | What it does |
| --- | --- |
| `InvoiceRequest` in `shop/billing/invoiceRequest.ts` | new interface `{ orderId, customer, netCents }`: what billing needs to know, in billing's words |
| `InvoiceService` | `invoice(request)` replaces `invoiceFor(order)`; `find` and `all` stay |
| `PaymentListener` in `shop/billing/paymentListener.ts` | new interface with `invoicePaid(orderId: string): void` |
| `PaymentService` | `new PaymentService(invoices, listener)`; `recordPayment` keeps its rules and then tells the listener |
| `MarkOrderPaid` in `shop/orders/markOrderPaid.ts` | new; `new MarkOrderPaid(orders)` provides the listener by marking the order in the repository paid |
| `OrderService` | builds the `InvoiceRequest` from the order (net = sum of quantity × unit price) |
| `shop/app.ts` | `createShop()` wires the same shop as before, with a `MarkOrderPaid` as the listener |

The rules do not change:

- Invoices are numbered `INV-1`, `INV-2`, ... per `InvoiceService`. VAT is 20 % of the net,
  rounded half up to whole cents: `Math.floor((net * 20 + 50) / 100)`.
- Placing an order saves it, invoices it and leaves it `"INVOICED"` with the invoice id. A
  duplicate id is refused before anything is saved or invoiced.
- `recordPayment(invoiceId, cents)`: an unknown invoice or an amount other than the invoice
  total throws `RangeError`; paying an invoice twice throws an `Error` that is not a
  `RangeError`; otherwise the order becomes `"PAID"`. A rejected payment changes nothing.

## What the grading tests check

- The folder graph, read from the source: billing uses nothing in orders, and there is no cycle
  between the shop's folders.
- The listener is a port in billing, and the payment service works with any listener.
- Every rule above, through `createShop()` and through billing alone.
