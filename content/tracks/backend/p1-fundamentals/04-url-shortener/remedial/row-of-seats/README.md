# A Row of Seats

Practice for *URL Shortener*. Four friends want to sit together in the cinema. If one of the seats is gone, they want none. Let the **database** guard this rule: it has seen every booking, and your Java code has not. Write `Booking` with plain JDBC. The table is done:

```sql
CREATE TABLE bookings (
    show_id  INT         NOT NULL,
    seat     VARCHAR(5)  NOT NULL,
    customer VARCHAR(50) NOT NULL,
    PRIMARY KEY (show_id, seat)
)
```

| Method | What it does |
| --- | --- |
| `boolean book(int show, String customer, List<String> seats)` | books **all** seats in one transaction, or none. `false` when one of them is taken |
| `Set<String> taken(int show)` | the seats that are gone, sorted as text |
| `int cancel(int show, String customer)` | removes the bookings of this customer for this show and returns how many |
| `Map<Integer, Integer> soldByShow()` | how many seats each show has sold, the best one first, the same number by show |

- Do not ask first with a `SELECT` whether the seats are free: between your question and the `INSERT`, somebody else can take them. Just insert. When the primary key says no, the SQL state is `23505`: roll back and return `false`. Every other `SQLException` rolls back too and goes to the caller.
- Afterwards the connection is as before: switch `autoCommit` back to what it was.
- Every value goes in with a `?`. An empty list of seats: `IllegalArgumentException`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
