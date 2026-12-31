# The Reset Link

Practice for *Password Storage*. "I forgot my password" sends a link with a secret. For half an hour, this secret **is** the password. Write `ResetLinks` in `reset.py`.

`ResetLinks(rows, clock)`: `rows` is a dict that stands for the database table, and `clock()` returns the seconds as a number.

**`create(user)`** returns the secret for the link:

- it comes from `secrets.token_urlsafe(32)`;
- the database must **not** have it, only its SHA-256 as a hex text. (For a password that would be wrong: it needs scrypt and a salt. A random text of 256 bits cannot be guessed, so a fast hash is enough.) A row is `rows[digest] = {"user": user, "expires": seconds}`;
- it is good for 30 minutes, and it ends all older links of this user.

**`redeem(secret)`** returns the user, or `None` for a wrong, used or old secret. A link works **once**: its row disappears, also when it was too old. Exactly at the end of the 30 minutes it is too old. What a stranger sends can be anything: a very long text, or letters that are not ASCII. That gives `None` and no exception.

**`request(user, known_users, send)`** is what the web page calls. It always returns the same sentence, `If this address is known, we sent a link.`, and calls `send(user, secret)` only for a known user. Otherwise the page tells a stranger who has an account. When `send` throws, the same sentence comes back, and the link must not
stay in the database.

`clean_up()` removes all rows that are too old and returns how many.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
