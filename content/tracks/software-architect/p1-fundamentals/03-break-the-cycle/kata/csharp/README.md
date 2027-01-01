# Break the Cycle (C#)

The shop has two namespaces, and they depend on each other:

```text
Dojo.Shop.Orders  ──── OrderService calls InvoiceService ───▶  Dojo.Shop.Billing
Dojo.Shop.Orders  ◀─── InvoiceService reads Order ──────────  Dojo.Shop.Billing
Dojo.Shop.Orders  ◀─── PaymentService marks it paid ────────  Dojo.Shop.Billing
```

The C# compiler does not complain: inside one assembly, namespaces may use each other freely.
Run the architecture test: `ClassGraph.NamespaceDependencies` shows the cycle. Your job is to
keep **`orders -> billing`** and remove every use of orders from billing, so billing could
become a library (or a service) of its own.

## The target design

| Type | What it does |
| --- | --- |
| `Billing.InvoiceRequest` | new record `(string OrderId, string Customer, long NetCents)`: what billing needs to know, in billing's words |
| `Billing.InvoiceService` | `Invoice(request)` replaces `InvoiceFor(order)`; `Find` and `All` stay |
| `Billing.IPaymentListener` | new **interface** with `void InvoicePaid(string orderId)` |
| `Billing.PaymentService` | `new PaymentService(invoices, listener)`; `RecordPayment` keeps its rules and then tells the listener |
| `Orders.MarkOrderPaid` | new; `new MarkOrderPaid(orders)` provides the listener by marking the order in the repository paid |
| `Orders.OrderService` | builds the `InvoiceRequest` from the order (net = sum of quantity × unit price) |
| `Dojo.Shop.App` | `App.Create()` wires the same shop as before, with a `MarkOrderPaid` as the listener |

The rules do not change:

- Invoices are numbered `INV-1`, `INV-2`, ... per `InvoiceService`. VAT is 20 % of the net,
  rounded half up to whole cents: `(net * 20 + 50) / 100`.
- Placing an order saves it, invoices it and leaves it `OrderStatus.Invoiced` with the invoice
  id. A duplicate id is refused before anything is saved or invoiced.
- `RecordPayment(invoiceId, cents)`: an unknown invoice or an amount other than the invoice
  total throws `ArgumentException`; paying an invoice twice throws `InvalidOperationException`;
  otherwise the order becomes `OrderStatus.Paid`. A rejected payment changes nothing.

## What the grading tests check

- The namespace graph, read from the compiled types: billing uses nothing in orders, and there
  is no cycle between the shop's namespaces.
- The listener is an interface in billing, and the payment service works with any listener.
- Every rule above, through `App.Create()` and through billing alone.
