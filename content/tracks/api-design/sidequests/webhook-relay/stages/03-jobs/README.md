Write `Jobs(Supplier<String> ids)`: work that takes minutes is accepted at once and followed
through a status resource. JSON bodies are written exactly as shown, keys in this order.

| Method | Answer |
| --- | --- |
| `submit(idempotencyKey, payload)` | `202` with headers `Content-Type: application/json`, `Location: /jobs/<id>`, `Retry-After: 5`, body `{"id":"<id>","status":"pending"}` (the new id from `ids`) |
| `status(id)` while pending or running | `200`, `Content-Type: application/json` and `Retry-After: 5`, body `{"id":"<id>","status":"running"}` (or `pending`) |
| `status(id)` once succeeded | `303` with only `Location: <result url>`, empty body |
| `status(id)` once failed | `200`, only `Content-Type: application/json`, body `{"id":"<id>","status":"failed","error":"<reason>"}` |
| `status(id)` unknown | `404` problem: `Content-Type: application/problem+json`, body `{"type":"about:blank","title":"Not Found","status":404,"detail":"No job <id>"}` |

**Idempotency.** A non-null key seen before with the **same** payload returns the earlier job's
`202` again, without creating a job; with a different payload it is a `422` problem, title
`Unprocessable Content`, detail `Idempotency-Key reused with a different request`.

**The worker side.** `start(id)` (pending → running), `complete(id, resultUrl)` and
`fail(id, reason)` (from running) move a job on; any other move, or an unknown id, throws
`IllegalStateException`.
