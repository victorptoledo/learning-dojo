Add `NotFound` and `Forbidden` (both `Exception`s) and `Guard`, with an `audit` list.

- `require(user, action, document)` returns when `can` allows. Otherwise it appends
  `(user.id, action, document.id, reason)` to `audit` with the **real** reason, then raises:
  - `NotFound("document ID not found")` when the user may not even `read` the document, so
    the answer is the same as for a document that does not exist (no leak of what exists);
  - `Forbidden(reason)` when they may read it but not do this.
- `visible(user, documents) -> list[str]`: the ids of the documents the user may read, in the
  order given.

> [!TIP]
> The audit keeps the truth for the security team; the exception tells the user only what
> they are already allowed to know.
