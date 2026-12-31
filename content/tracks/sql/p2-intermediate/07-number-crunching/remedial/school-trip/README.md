# School Trip

Practice for *Number Crunching*. The table `trips` (see `fixture/01_trips.sql`) has `id`, `place`,
`pupils` (integer), `distance_km` (integer) and `cost numeric(8, 2)`.

| File | Columns | Task |
| --- | --- | --- |
| `buses.sql` | `place`, `buses`, `empty_seats` | A bus has **40 seats**: how many buses each trip needs, and how many seats stay empty. No pupils, no bus. By place |
| `shares.sql` | `place`, `share`, `rest` | The cost divided by the pupils, rounded **down** to whole cents, and the cents that the school pays so that nothing is missing: `cost - share * pupils`. Leave out trips without pupils. By place |
| `distance_bands.sql` | `band`, `trips` | How many trips in each band of 50 km: band 0 is 0 to 49 km, band 50 is 50 to 99 km, and so on. Only bands with trips, by band |

`buses`, `empty_seats` and `band` are whole numbers.

Watch out:

- `pupils / 40` with two integers drops the fraction: 41 pupils would get one bus.
- `round(10.00 / 3, 2)` can go up, and then the shares add up to more than the cost. `trunc(x, 2)` and
  `floor(x * 100) / 100` never do.

Tools: `ceil(pupils / 40.0)`, `trunc(numeric, digits)`, integer division, `GROUP BY` on an expression.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
