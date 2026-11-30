Write `pipeline.py` with `main(argv: list[str]) -> int`, which returns the exit code:

```text
python pipeline.py clean RAW_FILE OUT_DIR
```

## The raw file

UTF-8, possibly with a byte order mark. The first line is a header with these six columns,
in **any order**; header names ignore case and surrounding spaces, and extra columns are
ignored:

`order_id`, `sold_at`, `store`, `product`, `quantity`, `unit_price`

Every other line is one order, comma-separated (a field may be quoted, as in CSV, but a record
never spans two lines). Blank lines are skipped and are not rejects.

## Rules, checked in this order (the first one that fails is the reason)

| Reason | When |
|---|---|
| `wrong_field_count` | the line does not have as many fields as the header |
| `missing_order_id` | `order_id` is empty after trimming |
| `bad_date` | `sold_at` is not `2026-11-02`, `2026-11-02 08:15` (time dropped) or `02/11/2026` (day/month/year), or not a real date |
| `missing_store` | `store` is empty after trimming |
| `missing_product` | `product` is empty after trimming |
| `bad_quantity` | `quantity` is not a whole number of at least 1 |
| `bad_price` | `unit_price` is not a number above 0 with at most 2 decimals; both `3.50` and `3,50` are fine |
| `duplicate` | an earlier accepted line has the same `order_id` (the first one is kept) |

Accepted values are cleaned: every field trimmed, `store` upper-cased, runs of spaces inside
`product` collapsed to one, the date written as `YYYY-MM-DD`, the quantity as a plain integer
(`007` is `7`) and the price with a dot and exactly two decimals (`3,5` is `3.50`).

## What it writes

`OUT_DIR` is created if needed; both files are rewritten on every run, so running twice on
the same input gives the same bytes. UTF-8, `\n` line endings, no byte order mark:

- `OUT_DIR/orders.csv`: header `order_id,sale_date,store,product,quantity,unit_price`, then
  the accepted orders in input order;
- `OUT_DIR/rejects.csv`: header `line,reason,raw`, where `line` is the line number in the raw
  file (the header is line 1) and `raw` is that line exactly as it was, without the line end.

Write both with the `csv` module, so a product with a comma comes out quoted.

It prints `kept N, rejected M` and exits with:

| Code | When |
|---|---|
| `0` | the file was cleaned |
| `2` | wrong arguments, the raw file does not exist, or the header lacks one of the six columns; the message goes to `stderr` and no file is written |
| `3` | more than 20% of the non-blank orders were rejected: both files are still written, but the run fails so the load does not happen (a quality gate) |

> [!TIP]
> `csv.reader([line])` parses one physical line, and `enumerate(text.splitlines(), start=1)`
> gives the line numbers. `decimal.Decimal` keeps `0.10` exact; `datetime.strptime` refuses
> `31/02/2026` for you.
