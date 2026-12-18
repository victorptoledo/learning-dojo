Write the value object `Money` and the aggregate `Order`.

**`Money(cents, currency)`** rejects a currency that is not three capital letters and negative
cents (`IllegalArgumentException`). `zero(currency)`, `plus(other)` (another currency is an
`IllegalArgumentException`) and `times(quantity)` (negative is an `IllegalArgumentException`)
return new values. Being a record, two equal amounts are equal.

**`Order`** changes only through events. Each command checks its rule, then **records** an event:
apply it to the state, add one to `version()` and keep it in a pending list. `from(history)`
rebuilds an order by **applying** the same events without recording them, so the two paths share
one `apply`. `pullEvents()` returns the pending events and clears them.

| Command | Rule (`IllegalStateException` for a wrong status, `IllegalArgumentException` for bad input) | Event |
| --- | --- | --- |
| `place(id, customer)` | both non-blank | `OrderPlaced` |
| `addLine(sku, quantity, unitPrice)` | DRAFT; quantity > 0; a SKU already there at another price is refused; at most `MAX_LINES` (10) SKUs (`IllegalStateException`); one currency per order | `LineAdded` (the same SKU adds to its quantity) |
| `removeLine(sku)` | DRAFT; the SKU is in the order | `LineRemoved` |
| `confirm()` | DRAFT with at least one line (`IllegalStateException` if empty) | `OrderConfirmed(total)` |
| `cancel(reason)` | DRAFT or CONFIRMED | `OrderCancelled` |
| `markShipped()` | CONFIRMED | `OrderShipped` |

`from` refuses an empty history or one that does not start with `OrderPlaced`. `lines()` keeps
the order SKUs were first added; `total()` is `null` while there are no lines.
