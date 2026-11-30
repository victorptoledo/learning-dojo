The "your devices" page. `Session.java` is added for you.

| Method | Does |
|---|---|
| `login(username, password, device)` | like `login(username, password)`, which now means device `unknown` |
| `sessions(username) -> List<Session>` | the user's **active** sessions (not revoked, less than 30 days old): `Session(id, device, createdAt, lastUsedAt)`, most recently used first, ties newest login first; `lastUsedAt` is the login, then each refresh |
| `logout(accessToken)` | revokes the session of that access token |
| `logoutEverywhere(accessToken) -> int` | revokes every active session of that user, the current one too, and returns how many |
| `revokeSession(accessToken, sessionId)` | revokes another active session of the same user |

The three logout methods first check the access token like `authenticate`, and refuse with
`invalid token`. `revokeSession` refuses a session id that is unknown, `null`, already ended
or **another user's** with the same `session not found`: answering "forbidden" would confirm to
an attacker that the id exists.

A user has at most 5 active sessions (`MAX_SESSIONS`): the login that opens a sixth revokes the
least recently used one. Revoked and ended sessions do not count.

> [!TIP]
> One private method that lists a user's active sessions in the page's order serves the page,
> logout everywhere and the limit (whose victim is its last element).
