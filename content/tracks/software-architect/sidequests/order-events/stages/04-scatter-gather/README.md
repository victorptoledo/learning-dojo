To restock, a buyer asks the suppliers for prices. Each supplier is a `Suppliers.Supplier` (given)
with a name, the categories it sells, and a `quote(skus)` that answers with a
`CompletableFuture` of its own `SupplierQuote(sku, price, currency)`, with the price as text and a
decimal comma. Some answer late, some fail, some never answer.

Write `PriceQuotes(suppliers, timeout)`. A timeout that is zero or negative is an
`IllegalArgumentException`.

**`PriceQuotes.translate(quote)`**, static (the message translator): `"12,50"` is 1250 cents and
`"7"` is 700 in the quote's currency. Anything else (a decimal point, one decimal digit, a sign,
empty, or `null`) returns `null`.

**`gather(category, skus, currency)`** returns a `PriceQuotes.Result`:

- **Recipient list:** ask only the suppliers whose categories contain `category`, all at once,
  and wait at most `timeout` for all of them together, not per supplier.
- **Aggregator:** for each SKU asked for, keep the lowest price as an `Offer(sku, supplier,
  price)` in `best`. On a tie the supplier first in name order keeps it.
- **Reporting:** each supplier asked ends up in exactly one list, sorted by name:
  - `answered`
  - `timedOut`: no answer in time
  - `failed`: its future failed, or `quote` threw
- **Rejected quotes:** a quote whose price does not translate, or is in another currency, goes to
  `rejected` as `"<supplier>: <sku>"`. A quote for a SKU nobody asked for is ignored.
- **Missing SKUs:** SKUs with no offer go to `missing`, sorted.

> [!NOTE]
> Scatter-gather trades completeness for a deadline: a buyer is better served by four prices now
> than five prices whenever the slowest supplier recovers. The report of who did not answer is
> what lets someone follow up.
