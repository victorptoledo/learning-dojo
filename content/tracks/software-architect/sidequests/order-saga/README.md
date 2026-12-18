# Sidequest: Order saga

Aggregates, events, read models and sagas are easy to draw and easy to get subtly wrong: an
invariant checked in a service someone bypasses, two writers that overwrite each other, a
projection that counts a redelivered event twice, a refund that never happens. You build one
order service in package `dojo.orders`, in four stages:

1. **Aggregate:** `Money` as a value object, and an `Order` that guards its invariants and
   records every change as an event.
2. **Event store:** streams with optimistic concurrency, and a repository on top.
3. **Read model:** order summaries projected from the log, idempotent, in order and rebuildable.
4. **Saga:** reserve, charge and ship, with retries and compensations.

`OrderEvent` (the events), `Line` and `Services` (the other services, for stage 4) are given in
the starter. How it is checked: JUnit tests call what each stage README names. Build locally
with `mvn test`.

When you are done, `[A]` copies a review prompt: ask an AI where in a system you know event
sourcing would cost more than it gives, and where a plain table with an outbox would do.
