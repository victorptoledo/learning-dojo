# Sidequest: Order events

An event-sourced aggregate is the easy part. The costs come later: a stream that grows until
every load replays thousands of events, events written two releases ago that the new code no
longer reads, and other systems that answer in their own format, late or not at all. In the
Advanced phase you designed the aggregate, the outbox and the projection. Here the `Order`
aggregate is given, and you build what it needs to live for years, in package `dojo.orders`, in
four stages:

1. **Event store:** streams with optimistic concurrency, and a repository on top.
2. **Snapshots:** load from the latest snapshot and the events after it.
3. **Upcasting:** stored events with a schema version, and upcasters that bring old ones up to
   date.
4. **Scatter-gather:** ask every supplier of a category at once, translate their prices and keep
   the best, with a deadline.

`Order` (with its `Snapshot`), `OrderEvent`, `Line`, `Money` and `Suppliers` (for stage 4) are
given in the starter. How it is checked: JUnit tests call what each stage README names. Build
locally with `mvn test`.

When you are done, `[A]` copies a review prompt: ask an AI which of your events would be hardest
to change once a year of them is stored, and what you would do before the first release to make
that easier.
