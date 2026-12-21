# Visits Without Temporal

A Node.js 24 analytics service groups visits by day, computes retention windows and encodes
visitor ids for URLs. Node.js 26 has `Temporal`, `Map.getOrInsertComputed` and base64 methods on
`Uint8Array` for each of these; on 24 you use `Date` in UTC, `get` and `set`, and `Buffer`.
Press **Enter** to create the kata folder and open it.
