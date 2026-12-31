# Nothing Became Slower

Practice for *What Do the Bad Ones Share?* An average has two reasons to change. The pages became slower, or people visit **other** pages: more slow reports, fewer fast start pages. Then nobody has broken anything, and you search for a mistake that does not exist. Write `mix.py`. The numbers are a dictionary from the group (a page, for example) to
`(count, mean)`.

**`explain(before, after) -> Explained`** splits the change of the average into two parts:

- `before` and `after`: the average over all requests;
- `real`: what the groups themselves have done. For each group: its part of the requests **after**, times the change of its own mean. Added up;
- `mix`: the rest. `mix + real` is exactly `after - before`;
- `groups`: a dictionary from the group to its piece of `real`, the largest change first (without its sign), then by name. Pieces of 0 are left out.

A group that is there only before or only after has no change of its own: it belongs to the mix. A count of 0 is like a missing group. No requests at all in one of the two: `ValueError`.

**`verdict(explained, limit) -> str`**, with `limit` in the same unit. "Large" means at least the limit, without its sign:

| Verdict | When |
| --- | --- |
| `slower: report (+80.0)` | the change is large and `real` is at least as large as `mix`, both without their signs. With the first group and its piece. `faster: …` when `real` is negative |
| `other requests (+120.0)` | the change is large, and the mix is the larger part. With `mix` |
| `hidden: report (+80.0)` | the change is **not** large, but `real` is. The mix hides it, and the dashboard looks fine |
| `nothing` | otherwise |

The numbers have a sign and one digit after the point.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
