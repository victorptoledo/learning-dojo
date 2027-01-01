# Problem Responses (Python)

A small bank API answers every failure with `200 OK` and `{"error": "..."}`, accepts any input,
and would happily send an internal error message to the world. Give it the right status codes
and make **every** error an RFC 9457 problem detail (`application/problem+json`).

`bank.py` holds `Account`, `Withdrawal`, `WithdrawalRequest` (a Pydantic model with its
constraints), the domain errors and `Bank` (in memory: `acc-1` Ada 100.00, `acc-2` Linus 5.00,
`acc-3` Grace 20.00 and **frozen**) and is written. Change the endpoints in `api.py` and write
`add_problem_handlers` in `problems.py`.

## Successful requests

| Request | Answer |
| --- | --- |
| `GET /accounts/{id}` | `200`, the account |
| `POST /accounts/{id}/withdrawals` (validated) | `201 Created`, `Location: .../accounts/{id}/withdrawals/{withdrawal_id}`, the withdrawal |

## Errors

Every problem has `type`, `title`, `status`, `detail` and `instance` (the request path). Types
start with `https://api.dojo.example/problems/` (the constant `TYPES`).

| Cause | Status | `type` suffix | `title` | `detail` | Extension members |
| --- | --- | --- | --- | --- | --- |
| `AccountNotFound` | 404 | `account-not-found` | `Account not found` | the message | |
| `AccountFrozen` | 409 | `account-frozen` | `Account frozen` | the message | |
| `InsufficientFunds` | 422 | `insufficient-funds` | `Insufficient funds` | the message | `balance`, `requested` (numbers, cents) |
| invalid fields (`RequestValidationError`) | 400 | `validation-error` | `Invalid request` | `the request has N invalid field(s)` | `errors`: a list of `{"pointer": "#/field", "detail": "..."}`, sorted by pointer |
| malformed JSON, unknown path | 400, 404 | (`about:blank`) | the name of the status | | |
| anything else | 500 | (`about:blank`) | `Internal Server Error` | `an unexpected error occurred` | |

```json
POST /accounts/acc-2/withdrawals {"amountCents": 900, "reference": "bike"}
→ 422 Content-Type: application/problem+json
{
  "type": "https://api.dojo.example/problems/insufficient-funds",
  "title": "Insufficient funds",
  "status": 422,
  "detail": "balance 500 is less than the 900 requested",
  "instance": "/accounts/acc-2/withdrawals",
  "balance": 500,
  "requested": 900
}
```

Use the singular for one error: `the request has 1 invalid field`. A `500` must not reveal
anything about the bug: no type of error, no message, no host names. Log it on the server
instead.

> Tip: `@app.exception_handler(SomeError)` registers a function that takes the request and the
> error and returns a `JSONResponse(..., media_type="application/problem+json")`. FastAPI
> reports malformed JSON as a `RequestValidationError` too, whose only error has the type
> `json_invalid`; unknown paths are Starlette's own HTTP error (`HTTPException` in
> `starlette.exceptions`).
