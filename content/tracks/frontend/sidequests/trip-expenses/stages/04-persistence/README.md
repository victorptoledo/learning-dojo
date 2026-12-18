**Keep the trip.** Save the expenses in `localStorage` under `trip-expenses`, as a JSON array
of `{ "description", "cents", "paidBy", "split" }` (cents a whole number, split an array of
names), after every add, delete and undo, and show them when the page opens. If the stored value
is missing or is not valid JSON, start with an empty trip, without an error.

**Show another currency.** Add, before the form:

```html
<p>
  <label for="currency">Show amounts in</label>
  <select id="currency">
    <option>EUR</option>
    <option>USD</option>
    <option>GBP</option>
  </select>
</p>
<p id="rates-status" role="alert"></p>
```

When the page opens, `fetch("/api/rates")`; it answers `{ "EUR": 1, "USD": 1.08, "GBP": 0.84 }`
(euros to each currency). Keep the select **disabled** until the rates arrive. Choosing a
currency shows every amount (rows, total, balances, transfers) converted from euro cents,
rounded to the cent, formatted with `Intl.NumberFormat("en-IE", { style: "currency", currency })`
(`US$48.60`, `£37.80`). New expenses are still entered and stored in euros.

If the request fails (a network error or a status that is not OK), put
`Exchange rates are unavailable, so amounts are shown in euros.` in `#rates-status`, keep the
select disabled and show euros.

**Remember the choice in the URL.** Choosing USD or GBP sets `?currency=USD` with
`history.replaceState`; choosing EUR removes the parameter. Opening the page with
`?currency=GBP` selects GBP once the rates have arrived; an unknown currency is ignored.

> [!TIP]
> One `render()` that draws everything from the expense list and the current currency makes
> each feature a small change: load, then render; on change, set the currency, then render.
