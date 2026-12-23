Finding lines is half of the work. The other half is to see which group they belong to, and when they began.

**`summarize(records, by, measure=None)`** groups records by the field `by` (nested names work as in the queries) and
returns a list of dicts, the largest group first and then by name:

- `group`: the value as text, or `"(none)"` when the field is missing or `null`;
- `count`: how many records;
- only with `measure`: `mean` (3 decimals), `p95` (nearest rank: the value at position `ceil(0.95 × n)` in sorted order)
  and `max` of that field. Values that are not numbers are left out, and with no numbers at all the three are `None`.

**`timeline(records, step)`** counts the records in intervals of `step` seconds. It returns a list of `(start, count)`, with
`start` in seconds since 1970 and a multiple of `step`. Every interval between the first and the last is there, **also those
with 0**. `ts` is ISO 8601; without an offset it is UTC. Records without a readable `ts` are left out.

> [!NOTE]
> The zeros are the point of a timeline. A service that stopped writing for five minutes looks healthy in a list of
> counts from which the empty minutes are missing.

`records` may be a generator, so go through it once.
