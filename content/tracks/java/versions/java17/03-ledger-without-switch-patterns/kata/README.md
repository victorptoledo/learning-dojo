# Ledger Without Switch Patterns

A bank account service keeps a list of events, oldest first. `Event` (already written) is a
sealed interface with three records: `Deposit(account, cents)`, `Withdrawal(account, cents)`
and `Transfer(from, to, cents)`. Amounts are in cents and always positive.

The service runs on **Java 17**: the kata's `pom.xml` sets `maven.compiler.release` to 17 and
the dojo compiles it with `--release 17`. So `switch` cannot take type or record patterns, and
lists have no `getFirst`, `getLast` or `reversed`. Implement `Ledger`:

1. `describe(event)`:
   - `Deposit("alice", 500)` is `"deposit 500 to alice"`
   - `Withdrawal("bob", 200)` is `"withdrawal 200 from bob"`
   - `Transfer("alice", "bob", 300)` is `"transfer 300 from alice to bob"`
2. `balances(events)`: the balance of every account, in the order each account **first
   appears** in the events (a transfer names `from` before `to`). A deposit adds, a withdrawal
   subtracts and a transfer moves the amount. Balances may go below zero. The map is
   unmodifiable.
3. `newest(events, n)`: the last `n` events, **newest first**. When `n` is larger than the
   list, all of them. A negative `n` throws `IllegalArgumentException`. The list is
   unmodifiable and does not change when the caller later changes the events.

> Tip: `if (event instanceof Deposit d)` tests the type and names the record in one step. End
> the chain with a `throw`: on 17 the compiler cannot check that all three types are handled.
