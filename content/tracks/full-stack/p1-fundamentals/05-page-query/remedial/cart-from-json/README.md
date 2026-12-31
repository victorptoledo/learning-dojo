# The Cart From the Browser

Practice for *From Tables to a Page*. That kata turned tables into JSON. Now the JSON comes **from** the browser, and one query must check it. The table `request` has one row with one column `body` of the type `jsonb`:

```json
{"cart": [{"sku": "TEA", "quantity": 2, "price": 1}, {"sku": "CUP", "quantity": 1}]}
```

The shop has `products(sku, name, price_cents, stock)`. A cart has each `sku` at most once. The `price` is what the browser believes. Never use it.

**`cart_lines.sql`**: one row for each line of the cart, in the order of the cart:

| Column | Meaning |
| --- | --- |
| `line` | 1, 2, 3, … |
| `sku` | from the cart |
| `quantity` | from the cart |
| `line_cents` | the quantity times the price **from the table**, or `NULL` when the line has a problem |
| `problem` | `unknown product`, or `only 3 left` when the stock is too small, otherwise `NULL` |

**`cart_answer.sql`**: one row with one `jsonb` document for the browser:

```json
{"ok": false, "totalCents": 900, "problems": [{"line": 2, "sku": "CUP", "text": "only 0 left"}]}
```

- `ok` is true when there is no problem.
- `totalCents` is the sum of all lines without a problem, and 0 when there are none.
- `problems` has the lines with a problem, in the order of the cart, and is `[]` without any. Never `null`.

An empty cart is `{"ok": true, "totalCents": 0, "problems": []}`. The function `jsonb_array_elements(…) WITH ORDINALITY` turns a list into rows with numbers.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
