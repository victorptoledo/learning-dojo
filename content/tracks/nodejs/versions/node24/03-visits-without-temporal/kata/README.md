# Visits Without Temporal

This service supports **Node.js 24**, so it cannot use what arrived in 25 and 26: `Temporal`,
`Map.prototype.getOrInsert` and `getOrInsertComputed`, `Iterator.concat`, and
`Uint8Array.fromBase64`, `toBase64`, `fromHex` and `toHex`. The dojo runs Node.js 26, so tests
whose names contain `structure` check that `visits.ts` does not use them. Days are strings in
the form `YYYY-MM-DD`, always in UTC. Write:

1. `addDays(day, days)`: the day `days` later (or earlier, if negative), across months, years
   and leap days. `addDays("2024-02-28", 1)` is `"2024-02-29"`. A string that is not a real day
   (`"2026-02-30"`, `"2026-2-3"`, `"hello"`) throws `RangeError`.
2. `daysBetween(from, to)`: the whole number of days from `from` to `to`, negative if `to` is
   earlier. Same `RangeError` rule.
3. `dayOf(timestamp)`: the UTC day of a timestamp in milliseconds.
4. `bucketByDay(visits)`: a `Map` from day to the visits of that day, for visits
   `{ visitor: string, at: number }`. Keys appear in the order of their first visit, and the
   visits of each day keep their order.
5. `encodeVisitor(bytes)` and `decodeVisitor(text)`: base64url without padding, both ways.
   `decodeVisitor` throws `RangeError` for text with characters outside the base64url alphabet.
