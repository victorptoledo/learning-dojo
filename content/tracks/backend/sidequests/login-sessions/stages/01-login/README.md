Write `login(username, password) -> TokenPair` and `authenticate(accessToken) -> Optional<Principal>`.

**Usernames** are trimmed and lower-cased (`Locale.ROOT`) before anything else: `" Ana "` is
`ana` for the lockout, for `Users.check` and in the `Principal`.

**A login** that `Users.check` accepts opens a new session and returns:

| Field | Value |
|---|---|
| `accessToken`, `refreshToken` | two tokens, each 32 bytes from `SecureRandom` in base64url without padding (43 characters) |
| `accessExpiresAt` | now + 15 minutes (`ACCESS_TTL`) |
| `refreshExpiresAt` | now + 7 days (`REFRESH_TTL`) |

Sessions are numbered `s1`, `s2`, ... in the order they open, across all users.

**Refusals**, as `AuthException` with the reason:

| Case | Reason |
|---|---|
| a `null` username or password, an unknown user or a wrong password (all the same, so an attacker cannot list your users) | `invalid credentials` |
| the username has 5 or more failed logins in the last 15 minutes (`MAX_FAILURES`, `LOCKOUT_WINDOW`); a failure at `t` stops counting at `t + 15 minutes` | `locked` |

A locked login is refused **before** `Users.check` is called, even with the right password, and
is not a new failure. A successful login forgets the failures of that username.

**`authenticate`** returns the `Principal(username, sessionId)` of a known access token while
`now` is before its expiry, and `Optional.empty()` for anything else (`null`, unknown, expired,
a refresh token).

> [!TIP]
> Keep the failure times per username in a `Deque<Instant>` and drop the old ones from the front
> on every attempt: the window then slides by itself.

> [!WARNING]
> A lockout per username is also a weapon: anyone who knows Ana's username can lock her out
> with five wrong passwords, as often as they like. Real services soften it: they count
> failures per username **and** per client address, slow down (growing delays, a CAPTCHA)
> before they block, let a correct second factor through, and alert on many usernames
> failing from one address (password spraying). The contract here keeps the simple rule;
> ask the AI review how you would change it.
