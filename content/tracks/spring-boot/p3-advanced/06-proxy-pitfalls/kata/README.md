# Proxy Pitfalls

An inventory service uses three cross-cutting behaviours: an **audit** of every call to methods
marked `@Audited`, a **retry** of methods marked `@RetryOnConflict` when they lose an
optimistic-locking race, and **transactions**. All three are Spring AOP proxies, and all three
are broken or missing. The entity, the repository, the annotations, `AuditLog`, and two test
helpers (`ConflictSimulator` makes the next calls fail with a conflict, `TransactionProbe`
counts attempts, commits and rollbacks) are given.

## 1. `AuditAspect`

An `@Around` advice on every method annotated with `@Audited`. After each call it adds one
`AuditEntry`:

- `method`: `"SimpleClassName.methodName"`, such as `"InventoryService.reserve"`;
- `args`: the call's arguments, as a list;
- `outcome`: `"ok"`, or the simple class name of the exception, which is **rethrown unchanged**.

The audit must see **one** entry per call from outside, however many retries happen inside.

## 2. `RetryAspect`

An `@Around` advice on every method annotated with `@RetryOnConflict`. When the method throws
an `OptimisticLockingFailureException` (or a subclass), call it again, up to `attempts()` calls
in total (read it from the annotation). Any other exception is not retried. When the last
attempt fails, its exception propagates.

Every attempt must run in **its own transaction**: a failed attempt rolls back, and the next
one starts afresh and reads the row again. The method is also `@Transactional`, so this is a
question of **which proxy runs first**. The transaction advice has the lowest precedence; give
your aspects an explicit `@Order` so the audit is outermost, then the retry, then the
transaction.

## 3. `InventoryService.reserveAll`

`reserveAll(items)` reserves each item on its own and returns the skus it could not reserve.
`reserveOne` is `@Transactional(propagation = REQUIRES_NEW)` so that a missing item rolls back
alone. It does not: `reserveAll` calls it on `this`, which never goes through the proxy. A
failed item is left with negative stock. Fix it so the `REQUIRES_NEW` transaction really
happens (the usual fix moves `reserveOne` to another bean).

There is 1 test in `src/test/java/dojo/AuditTest.java` and 8 hidden ones.
