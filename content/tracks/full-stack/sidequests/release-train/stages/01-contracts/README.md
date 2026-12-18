Write consumer-driven contracts. The consumer writes what it needs from the provider as
interactions; the provider runs them on every build.

The starter gives the types and three **matchers**: `like(example)` (same shape: types, and the
keys of objects, recursively; extra keys are fine), `eachLike(example, min = 1)` (an array of at
least `min` items, each matching `example`) and `regex(pattern, example)` (a string matching
the whole pattern).

| Function | Does |
| --- | --- |
| `exampleOf(expected)` | the response a consumer's mock serves: each matcher replaced by its example (`eachLike` repeated `min` times) |
| `matchBody(expected, actual, path = "$")` | the problems, in order |
| `verifyContract(interactions, handler)` | calls the handler with each request, in order, and returns `{ description, ok, problems }` |

**Matching.** A matcher works as above. A plain object needs each of its keys (extra keys in
`actual` are fine), a plain array needs the same length and items, anything else must be equal.
Problems name the path (`$.lines[1].sku`): `missing`, `expected number, got string` (kinds:
`null`, `array`, or `typeof`), `"ORD-9" does not match /ord_[0-9a-z]+/`, `expected at least 2
items, got 1`, or `expected "paid", got "pending"` (values as JSON).

**Verifying.** A different status is `status: expected 404, got 410`, then the body problems
(when the interaction has a body). A handler that throws is `handler failed: <message>`.
