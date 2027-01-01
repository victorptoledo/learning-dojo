# Idempotent Payments (Go)

`FakeGateway` is the card processor: every charge moves money (it counts them), it is slow (50
ms), and it declines amounts ending in 13. `PaymentStore` stands for the database: each of its
methods is one short transaction, and the idempotency key is a **primary key**, so a key can be
inserted only once. Both are written, with the types, the errors and the problem details. You
write `PaymentService` in `service.go` and the endpoint in `api.go`.

## POST /payments

```text
POST /payments
Idempotency-Key: 6f1c...                    required; missing or blank → 400
{"account": "acct-1", "amountCents": 2500}  validated

→ 201 Created, Location: /payments/{id}, Idempotent-Replayed: false|true, the payment
```

## Rules (`NewPaymentService(gateway, store).Pay(key, request)`)

1. **New key**: insert the key with the request's fingerprint, **then** call the gateway
   (outside any transaction: it is slow and remote), then save the payment and finish the key
   in one step.
2. **Known key, same fingerprint, finished**: **replay**: return the same payment (same id,
   same charge id) with `Idempotent-Replayed: true`, and **do not charge**.
3. **Known key, different fingerprint**: `ErrKeyReused` (**422**).
4. **Known key, not finished yet** (the first request is still running): `ErrInProgress`
   (**409**).
5. **Two requests insert the same key at once**: the store lets only one insert win; the loser
   gets `ErrDuplicateKey` and is treated as rule 2, 3 or 4.
6. **Declined**: finish the key as declined, with the gateway's message, and answer a
   `DeclinedError` (**402**); a retry with the same key replays the 402 **without charging
   again**.

Ten concurrent requests with one key must charge **exactly once**, and each gets `201` or
`409`.

> Why insert first and look afterwards? "Is the key there? No? Then insert it" are two steps,
> and another request fits in between. The insert is one step, and the primary key decides the
> race. After any other failure of the gateway, such as a timeout, leave the key as it is:
> nobody knows if the money moved, so a retry must not charge.

> Tip: `store.InsertKey`, `store.FindKey`, `store.FinishPaid` and `store.FinishDeclined` are
> all you need. `errors.AsType` finds a `*DeclinedError`, which the gateway returns and `Pay`
> can return as it is.
