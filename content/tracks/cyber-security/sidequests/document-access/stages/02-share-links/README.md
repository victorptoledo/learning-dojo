Add `ShareLinks`, which keeps share links in memory.

| Method | Does |
|---|---|
| `create(document_id, role, expires_at, now) -> str` | a new token from `secrets.token_urlsafe(32)`; `role` is only `viewer` or `commenter` (a link never grants editing), and `expires_at` must be after `now` and at most 30 days after it; anything else is a `ValueError` |
| `stored_hashes() -> list[str]` | what is kept: the SHA-256 hex digest of each token, **never the token** (a leaked database must not leak working links) |
| `resolve(token, now) -> Link \| None` | the link (`document_id`, `role`, `expires_at`) when the token is known and `now` is before `expires_at`, else `None`; compare the digests with `hmac.compare_digest` |
| `revoke(token)` | forgets the link; an unknown token is fine |
| `can(token, action, document, now) -> Decision` | an unknown action is a `ValueError`; then, in order: `invalid or expired link`, `link for another document`, `document deleted`, `role ROLE cannot ACTION`, or allowed with `link as ROLE` |

> [!TIP]
> The token is shown to the user once, like a password reset link: everything you keep must
> be useless to someone who steals it.
