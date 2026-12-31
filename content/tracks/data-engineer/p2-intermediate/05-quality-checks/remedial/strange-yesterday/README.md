# Yesterday Was Strange

Practice for *Data Quality Checks*. Those checks look at rows. But when a source sends only half of its data, each row that did come is perfect. You see it only when you compare the **day** with other days. Write `volume.py`. `counts` is a dictionary from the `date` to the number of rows.

**`expected(counts, day, weeks=4) -> Range | None`**: a Sunday is not like a Monday. So look at the **same weekday** in the `weeks` weeks before (7, 14, 21, … days earlier). Take the median `m` of the numbers that are there, and the median `s` of their distances to `m`. (This is the MAD. Unlike the average, one crazy day does not disturb it.) The range is

`low = max(0, m - 3 * width)` and `high = m + 3 * width`, with `width = max(1.5 * s, 0.05 * m, 1)`.

With fewer than 3 numbers return `None`: we do not know enough.

**`check(counts, day, weeks=4) -> Finding`** returns `Finding(day, status, text)`:

| Status | Text | When |
| --- | --- | --- |
| `unknown` | `not enough history` | there is no range |
| `missing` | `no rows, expected 850 to 1150` | the day is not in `counts`, or it has 0 rows and `low` is above 0 |
| `low` | `400 rows, expected 850 to 1150` | under the range |
| `high` | `4000 rows, expected 850 to 1150` | above it |
| `ok` | `1000 rows` | inside; the borders are fine |

The borders in the text are rounded with `round`. A day that is missing without a range is `unknown`.

**`bad_days(counts, first, last, weeks=4) -> list[Finding]`** checks each day from `first` to `last` (both included) and returns those that are `missing`, `low` or `high`. A day that was found bad must **not count as history** for the later ones. Otherwise, after three broken Mondays, broken is normal.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
