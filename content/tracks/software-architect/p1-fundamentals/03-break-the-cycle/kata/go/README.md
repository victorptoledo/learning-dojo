# Break the Cycle (Go)

The shop has two components, each a folder with a package or two, and they depend on each
other:

```text
shop/orders/placing ──── Service calls InvoiceService ─────▶ shop/billing
shop/orders         ◀─── InvoiceService reads Order ────────── shop/billing
shop/orders         ◀─── PaymentService marks it paid ──────── shop/billing/payments
```

The Go compiler refuses an import cycle between **packages**, and this shop compiles:
`shop/orders/placing` uses `shop/billing`, which uses `shop/orders`, a different package. Seen
as **components** (the first folder below `shop`), orders and billing still depend on each
other, and neither can be moved out without the other. Run the architecture test:
`fitness.Components` shows the cycle. Your job is to keep **`orders -> billing`** and remove
every use of orders from billing, so billing could become a library (or a service) of its own.

## The target design

| Type | What it does |
| --- | --- |
| `billing.InvoiceRequest` | new struct `{ OrderID, Customer string; NetCents int64 }`: what billing needs to know, in billing's words |
| `billing.InvoiceService` | `Invoice(request)` replaces `InvoiceFor(order)`; `Find` and `All` stay |
| `payments.Listener` | new **interface** with `InvoicePaid(orderID string) error` |
| `payments.Service` | `payments.NewService(invoices, listener)`; `RecordPayment` keeps its rules and then tells the listener |
| `orders.MarkPaid` | new; `orders.NewMarkPaid(repository)` provides the listener by marking the order in the repository paid. It satisfies the interface without importing it |
| `placing.Service` | builds the `InvoiceRequest` from the order (net = sum of quantity × unit price) |
| `dojo/shop` | `shop.New()` wires the same shop as before, with a `orders.MarkPaid` as the listener |

The rules do not change:

- Invoices are numbered `INV-1`, `INV-2`, ... per `InvoiceService`. VAT is 20 % of the net,
  rounded half up to whole cents: `(net*20 + 50) / 100`.
- Placing an order saves it, invoices it and leaves it `orders.Invoiced` with the invoice id. A
  duplicate id is refused before anything is saved or invoiced.
- `RecordPayment(invoiceID, cents)`: an unknown invoice or an amount other than the invoice
  total returns an error; paying an invoice twice returns `payments.ErrAlreadyPaid`; otherwise
  the order becomes `orders.Paid`. A rejected payment changes nothing.

## What the grading tests check

- The component graph, read from the source: billing uses nothing in orders, and there is no
  cycle between the shop's components.
- The listener is an interface in billing, and the payment service works with any listener.
- Every rule above, through `shop.New()` and through billing alone.
