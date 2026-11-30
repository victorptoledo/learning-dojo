Add `refresh(refreshToken) -> TokenPair`: it trades a refresh token for a new pair **in the same
session** (same `sessionId`). Each refresh token works once; this is rotation.

Check in this order and throw `AuthException` with the first reason that applies:

| Check | Reason |
|---|---|
| `null`, unknown, or not a refresh token | `invalid token` |
| its session was revoked | `session revoked` |
| it was already used: someone kept a copy. **Revoke the session**, so the thief and the real client both lose it | `reuse detected` |
| `now` is at or after its expiry | `expired` |

A session lives at most 30 days from its login (`SESSION_LIFETIME`), however often it is
refreshed: a new refresh token expires in 7 days or when the session ends, whichever is first.

A revoked session is over everywhere: `authenticate` returns empty for all its access tokens,
even unexpired ones. Without a revocation, an older access token keeps working until it
expires (the API cannot call back every client that holds one).

> [!TIP]
> Reuse is checked before expiry on purpose: an old token coming back a week later is still a
> sign that it leaked.
