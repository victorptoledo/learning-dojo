# Webhook Guard

A payment provider calls your service with webhooks and signs each request, so you can tell
real events from forgeries and replays. Build the checks, then pin down the handler with
Mockito.

## 1. `SignatureHeader.parse` (regular expressions)

The header is a comma-separated list of `key=value` elements, such as

```text
t=1700000000,v1=5257a869e7ecebeda32affa62cdca3fa51cad7e77a0e56ff536d0ce8e108d8bd
```

- Spaces around an element are allowed; keys are a lowercase letter followed by lowercase letters
  or digits; values have no spaces, commas or `=`.
- `t` (exactly once): the timestamp in seconds, 1 to 12 digits.
- `v1` (at least once): a signature, exactly 64 **lowercase** hex digits. Keep them in order.
- Other keys (`v0`, future schemes) are ignored.
- Anything else, including `null`, an empty element or a repeated `t`, is an
  `IllegalArgumentException`.

Use `java.util.regex`: a precompiled `Pattern`, `matcher(...).matches()`, and named groups.

## 2. `Digests` and `WebhookVerifier` (the JDK's cryptography)

- `Digests.sha256Hex(text)`: SHA-256 of the UTF-8 bytes, as lowercase hex (`MessageDigest`,
  `HexFormat`).
- `sign(timestamp, payload)`: HMAC-SHA256 with the secret over `timestamp + "." + payload` in
  UTF-8, as lowercase hex (`javax.crypto.Mac`, `SecretKeySpec`).
- `verify(payload, header)`, in this order:
  1. `MALFORMED` when the header does not parse;
  2. `STALE` when the timestamp is more than the tolerance away from the clock's now, in either
     direction (exactly the tolerance is fine);
  3. `VALID` when **any** `v1` matches, compared in **constant time** (`MessageDigest.isEqual`
     on the bytes), otherwise `FORGED`.
- The constructor already copies the secret, so later changes to the caller's array do not
  matter.

## 3. `WebhookHandlerTest` (Mockito)

`StandardHandler` is given and correct. It verifies the request; on `VALID` it records the event
under `Digests.sha256Hex(payload)` unless the `EventLog` has already `seen` it (then
`DUPLICATE`); on `FORGED` it pages security with `Alerts.forgery(header)`; `STALE` and
`MALFORMED` are rejected without touching anything. `EventLog` and `Alerts` have no
implementation, and the handler needs a `WebhookVerifier`: **mock all three**.

Write at least **five** tests in `src/test/java/dojo/WebhookHandlerTest.java` (one is there as an
example). Always get the handler from `HandlerFactory.create(...)`: the grader swaps in **five
mutants**, copies of the handler with one bug each, and each must make at least one of your tests
fail. Stub with `when(...).thenReturn(...)`, check calls with `verify(...)`, `never()` and
`verifyNoInteractions(...)`.

There are 2 tests in `VisibleTest.java` and 16 hidden ones.
