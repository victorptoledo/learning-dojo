# Idempotent Payments (C#)

`FakeGateway` is the card processor: every charge moves money (it counts them), it is slow (50
ms), and it declines amounts ending in 13. `PaymentStore` stands for the database: each of its
methods is one short transaction, and the idempotency key is a **primary key**, so a key can be
inserted only once. Both are written, with the records, the errors and the problem details. You
write `PaymentService` in `PaymentService.cs` and the endpoint in `PaymentsApi.cs`.

## POST /payments

```text
POST /payments
Idempotency-Key: 6f1c...                    required; missing or blank → 400
{"account": "acct-1", "amountCents": 2500}  validated

→ 201 Created, Location: /payments/{id}, Idempotent-Replayed: false|true, the payment
```

## Rules (`new PaymentService(gateway, store).PayAsync(key, request)`)

1. **New key**: insert the key with the request's fingerprint, **then** call the gateway
   (outside any transaction: it is slow and remote), then save the payment and finish the key
   in one step.
2. **Known key, same fingerprint, finished**: **replay**: return the same payment (same id,
   same charge id) with `Idempotent-Replayed: true`, and **do not charge**.
3. **Known key, different fingerprint**: `PaymentException.KeyReused` (**422**).
4. **Known key, not finished yet** (the first request is still running):
   `PaymentException.InProgress` (**409**).
5. **Two requests insert the same key at once**: the store lets only one insert win; the loser
   gets a `DuplicateKeyException` and is treated as rule 2, 3 or 4.
6. **Declined**: finish the key as declined, with the gateway's message, and answer
   `PaymentException.Declined` (**402**); a retry with the same key replays the 402 **without
   charging again**.

Ten concurrent requests with one key must charge **exactly once**, and each gets `201` or
`409`.

> Why insert first and look afterwards? "Is the key there? No? Then insert it" are two steps,
> and another request fits in between. The insert is one step, and the primary key decides the
> race. After any other failure of the gateway, such as a timeout, leave the key as it is:
> nobody knows if the money moved, so a retry must not charge.

> Tip: `store.InsertKeyAsync`, `store.FindKeyAsync`, `store.FinishPaidAsync` and
> `store.FinishDeclinedAsync` are all you need. A parameter
> `[FromHeader(Name = "Idempotency-Key")] string? key` is the header.
