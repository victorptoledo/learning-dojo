# Break the Cycle (Python)

The shop has two packages, and they depend on each other:

```text
shop.orders  ──── OrderService calls InvoiceService ───▶  shop.billing
shop.orders  ◀─── InvoiceService reads Order ──────────  shop.billing
shop.orders  ◀─── PaymentService marks it paid ────────  shop.billing
```

Python does not complain: no single module imports itself in a circle, so the program starts.
Run the architecture test: `package_dependencies` shows the cycle. Your job is to keep
**`orders -> billing`** and remove every use of orders from billing, so billing could become a
library (or a service) of its own.

## The target design

| Type | What it does |
| --- | --- |
| `shop.billing.invoice_request.InvoiceRequest` | new frozen dataclass `(order_id, customer, net_cents)`: what billing needs to know, in billing's words |
| `shop.billing.invoice_service.InvoiceService` | `invoice(request)` replaces `invoice_for(order)`; `find` and `all` stay |
| `shop.billing.payment_listener.PaymentListener` | new `Protocol` with `invoice_paid(order_id) -> None` |
| `shop.billing.payment_service.PaymentService` | `PaymentService(invoices, listener)`; `record_payment` keeps its rules and then tells the listener |
| `shop.orders.mark_order_paid.MarkOrderPaid` | new; `MarkOrderPaid(orders)` provides the listener by marking the order in the repository paid |
| `shop.orders.order_service.OrderService` | builds the `InvoiceRequest` from the order (net = sum of quantity × unit price) |
| `shop.app` | `create()` wires the same shop as before, with a `MarkOrderPaid` as the listener |

The rules do not change:

- Invoices are numbered `INV-1`, `INV-2`, ... per `InvoiceService`. VAT is 20 % of the net,
  rounded half up to whole cents: `(net * 20 + 50) // 100`.
- Placing an order saves it, invoices it and leaves it `INVOICED` with the invoice id. A
  duplicate id is refused before anything is saved or invoiced.
- `record_payment(invoice_id, cents)`: an unknown invoice or an amount other than the invoice
  total raises `ValueError`; paying an invoice twice raises `RuntimeError`; otherwise the order
  becomes `PAID`. A rejected payment changes nothing.

## What the grading tests check

- The package graph, read from the source: billing uses nothing in orders, and there is no
  cycle between the shop's packages.
- The listener is a protocol (or an abstract class) in billing, and the payment service works
  with any listener.
- Every rule above, through `create()` and through billing alone.
