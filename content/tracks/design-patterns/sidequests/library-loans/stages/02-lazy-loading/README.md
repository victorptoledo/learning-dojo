A member's loans should load only when someone asks for them, and a report over many members must
not ask once per member.

**`Lazy<T>`** implements `Supplier<T>` (a virtual proxy for one value):

| Member | Does |
| --- | --- |
| `get()` | loads on the first call and keeps the value; if the loader throws, nothing is kept and the next call tries again |
| `isLoaded()` | whether it has a value |
| `set(value)` | fills it from outside, as a batch does; ignored once loaded |

**`Session`**:

- Every member gets a `Lazy` that loads that member's loans with one query
  (`loans WHERE member IN (<id>)`), or an empty list if they have none.
- `preloadLoans(members)` loads the loans of every given member not loaded yet, in one query, and
  fills their `Lazy`s. If all of them are loaded, it runs no query.

**`Report.overdue(session, memberIds, today)`** lists the loans not returned whose due date is
before `today`:

- Sorted by member id, then due date, then loan id.
- One line each: `Ana: Dune (due 2026-03-01, 9 days late)`.
- On a new session it takes at most three queries however many members it covers: members, then
  loans, then books. It queries no books when nothing is late.

> [!NOTE]
> The N+1 problem is lazy loading in a loop: one query for the list, then one per item. The cure
> is not eager loading everywhere, but loading in batches what this use case needs, as JPA's fetch
> joins, entity graphs and `@BatchSize` do.
