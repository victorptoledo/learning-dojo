# The Stolen Ticket

Practice for *Checkpoint 2*. An access token lives for minutes. To get a new one, the app has a **refresh token** that lives for weeks, and this is what a thief wants. The trick is **rotation**: each refresh token works once and gives you the next one. If an old one comes back, two people have it. Write `Sessions` in `sessions.py`.

`Sessions(clock)`: `clock()` returns the seconds as a number.

| Method | What it does |
| --- | --- |
| `login(user)` | starts a new **family** and returns its first token |
| `refresh(token)` | returns the next token of the same family |
| `logout(token)` | ends the family of the token. For an unknown token nothing happens |
| `active(user)` | how many families of the user can still refresh |

`refresh` raises `Refused` with one of these reasons:

- `unknown`: nobody has ever made this token;
- `ended`: the family was ended by a logout or by a theft;
- `expired`: the token is 14 days old, or the family (from its login) is 90 days old. Exactly that old is too old. The family itself does not end because of an old token;
- `reused`: the token was used before. **End the whole family**, also the newest token. You cannot know which of the two is the thief, so both must log in again. Only this family: the user's phone goes on when the laptop was robbed.

They are checked in the order of this list, with one exception that real life needs. The app sends its token, the answer gets lost in a tunnel, and the app sends the same token again. So when the token was used **less than 10 seconds** ago and its next token was not used yet, return the **same** next token again.

Tokens come from `secrets.token_urlsafe(32)`. Keep only their SHA-256 in memory. The exception needs one text: you may keep the **newest** token of each family, and no older one.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
