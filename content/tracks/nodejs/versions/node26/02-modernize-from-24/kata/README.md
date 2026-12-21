# Modernize Node.js 24 Code

A visit analytics module was written for Node.js 24 and now runs on **Node.js 26**. The code in
`visits.ts` is **correct**: the behaviour tests pass already. Replace its three Node.js 24
workarounds with the 26 way, **without changing what it does**:

1. Days are computed with `Date` at midnight UTC and `setUTCDate`. Use `Temporal.PlainDate`
   (and `Temporal.Instant` for `dayOf`). Keep the rules: days are `YYYY-MM-DD`, and anything else,
   including `2026-02-30`, throws `RangeError`.
2. `bucketByDay` gets each list with `get` and creates it with `set`. Use
   `getOrInsertComputed`.
3. Visitor ids are encoded with `Buffer`. Use `Uint8Array.prototype.toBase64` and
   `Uint8Array.fromBase64` with the `base64url` alphabet and no padding. Invalid text must still
   throw (the error type may change).

The grading tests check the behaviour and, in tests whose names contain `structure`, the source
of `visits.ts`.
