# The Concert List

Practice for *Library API*. Only the repository this time. The entity `Concert` (`band`, `city`, `day`, `priceCents`, `soldOut`) is done. Write four methods in **`ConcertRepository`**:

| Method | What it does | How |
| --- | --- | --- |
| `findByCityIgnoreCaseAndDayGreaterThanEqualOrderByDay(city, day)` | the concerts of a city from a day on, the first one first | the **name** is the query: declare it, nothing else |
| `cheapest(maxCents, limit)` | the concerts that are not sold out and cost at most `maxCents`, the cheapest first, then by band | `@Query` with JPQL, and a `Limit` parameter |
| `countByCity()` | a `CityCount(city, concerts)` for each city, the most concerts first, then by city | `select new dojo.CityCount(…) … group by` |
| `raisePrices(band, cents)` | adds `cents` to the price of all concerts of a band and returns how many changed | `@Modifying` with one `update` in JPQL |

An `update` query goes straight to the database. Entities that are already loaded do not notice, so write
`@Modifying(clearAutomatically = true, flushAutomatically = true)`: pending changes are written first, and what was loaded is forgotten afterwards.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
