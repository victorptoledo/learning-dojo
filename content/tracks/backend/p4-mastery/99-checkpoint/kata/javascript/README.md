# Checkpoint 4: Final Exam — Moving the Checkout out of the Monolith (TypeScript)

The shop is moving its checkout out of the monolith. Stock, payments and shipping are now three
services, and a checkout that spans them can no longer be one database transaction. The new
checkout goes to production behind a feature flag, a few users at a time, while the old one
keeps serving everyone else. At the same time, the `orders` table is renaming its
`customer_name` column to `customer` without downtime.

The order table (`Orders`), the sagas (`Saga` and `SagaStore`), the three services and their
fakes, the flag store and the request and result types are written. You write `CheckoutSaga`,
`Rollout`, `OrderBackfill` and the endpoints in `api.ts`, and you fix `LegacyCheckout`.

## 1. The saga: `CheckoutSaga`

`start(request)` adds a `PENDING` order and a `Saga` (step `RESERVING`), then runs it:

```text
RESERVING ──reserve──▶ CHARGING ──charge──▶ SHIPPING ──schedule──▶ DONE (order CONFIRMED)
     │                     │                    │
     └────── a service refuses: fail(reason) ──▶ COMPENSATING ──▶ COMPENSATED
                                                 (order CANCELLED with the reason)
```

- **Save the saga after every step.** A saga never changes: `moveTo(saga, next)` and
  `fail(saga, reason)` give a new one, and `sagas.save(saga)` stores it. Do **not** look for
  one transaction around it all: the remote calls cannot be rolled back, and a crash must leave
  the last step that was saved.
- Pass the saga's id to every service. It is their **idempotency key**: running a step again
  with the same id has no extra effect.
- When a service refuses a step (`StepFailed`), save the failed saga; it remembers the step in
  `failedAt`. While `COMPENSATING`, undo in reverse order what ran **before** the failed step:
  a failure at shipping refunds and releases, at charging it releases, at reserving there is
  nothing to undo. Then the order is `CANCELLED` with the reason and the saga is `COMPENSATED`.
- `Crash` stands for the process dying. Do not catch it: throw it again if a `catch` gets it.
- `resume(sagaId)` runs a saga on from its saved step. A finished saga only returns its result.
  `resumeStuck()` resumes every saga that is not finished and returns how many it resumed.
- The result is a `CheckoutResult` with the order's id, status and reason, and the path
  `"saga"`.

## 2. Expand and contract

The `orders` table has both columns now (**expand**). Until the old column can be dropped
(**contract**):

- **Every writer fills both.** The saga does, and `LegacyCheckout` must too: as written, it
  fills only `customer_name`.
- **`OrderBackfill.runBatch(batchSize)`** copies the old column into the new one for up to that
  many rows that have no `customer`, lowest ids first, in one SQL statement or transaction, and
  returns how many rows it changed. It never overwrites a `customer` that is already there, so
  it is safe to run again. `remaining()` counts the rows that still have no `customer`.
- **Reads** (`GET /orders/{id}`, an `OrderView`) use `customer`, and `customer_name` only when
  `customer` is `null`. Unknown ids are `404`.

## 3. The rollout: `Rollout.enabled(flag, user)`

- A flag the `FlagStore` does not know is **off**.
- A user in the flag's `allow` set always has it.
- Otherwise the user's **bucket** decides: the CRC-32 (`crc32` from `node:zlib`) of
  `"flag:user"` in UTF-8, modulo 100. The flag is on when the bucket is below `percent`. The
  same user always gets the same answer, and raising the percentage only adds users. `0` with
  no allow list is the kill switch.

## 4. The endpoint

`POST /checkout` with the `X-User` header (`400` without it) and a validated `CheckoutRequest`
goes to the saga when `saga-checkout` is enabled for that user, and to `LegacyCheckout`
otherwise. It answers the `CheckoutResult`: `201` when the order is `CONFIRMED`, `422` when it
is `CANCELLED`.

> Tip: drive the saga with a loop that goes on until the saga is finished and looks at its step
> each time, with the handling of a refusal inside the loop, so that start, resume and a crash
> halfway all share the same code. For the backfill, one `update` whose `where` has a subquery
> with a `limit` is enough; the result of `run` says how many rows changed.
