# Who Was First?

Practice for *Quorum Store*. Two servers take writes while the network between them is broken. Later they compare. The time on a wall clock cannot tell you who knew what. A **version vector** can: for each server, it counts the writes that this version has seen. Write `Versions`, for vectors that are a `Map<String, Integer>` such as
`{a=2, b=1}`. A server that is missing counts as 0.

| Method | Returns |
| --- | --- |
| `next(vector, server)` | a new vector with one more write at this server |
| `compare(x, y)` | `SAME`, `BEFORE` (`y` has seen all of `x` and more), `AFTER` (the other way), or `CONFLICT`: each one has a write that the other one does not know |
| `merge(x, y)` | for each server the larger number: a version that has seen both |

Then write `Cart`, an immutable shopping cart with its versions. A `Version` has a vector and a set of items.

- `Cart.empty()` has one version: no items and an empty vector.
- `put(server, items)` is a write at a server by somebody who has seen **this whole cart**. The result has one version, whose vector is the merge of all versions here, plus one at that server.
- `sync(other)` puts the versions of both carts together, drops each one that is `BEFORE` another one, and keeps equal ones once. When it is a conflict, **both stay**. The order: by the text of their sorted items.
- `items()` is what the customer sees: the items of all versions together. A sock that was removed on one side may come back. A lost sock would be worse.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
