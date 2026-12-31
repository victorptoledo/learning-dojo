# My Devices

Practice for *SPA Session API*. There, Spring kept the sessions for you. Now write such a store yourself, in plain Java: `Sessions(Duration idle, Duration total, Clock clock)`. The page "My devices" needs it.

| Method | What it does |
| --- | --- |
| `String login(String user, String device)` | starts a session and returns its id |
| `Optional<String> user(String id)` | who is this? It also counts as a use of the session |
| `String renew(String id)` | gives the session a **new** id. The old one is dead. After a login or a new role this stops somebody who knew the old id. It counts as a use. An id that is not good: `IllegalArgumentException` |
| `void logout(String id)` | ends the session. An id that is not good: nothing happens |
| `List<Device> devices(String id)` | all good sessions of the same user, the last used one first (the same time: by the name of the device). `Device(name, lastUsed, current)`: `current` is true for the session that asks. Asking is a use too, so the current one is first. An id that is not good: an empty list |
| `int logoutOthers(String id)` | ends all other sessions of this user and returns how many good ones that were. An id that is not good: 0 |

- A session ends when it was not used for `idle`, **and** when `total` has passed since the login, even with somebody clicking all day. Exactly at this time it is over. `renew` does not start the total time again.
- An id has at least 128 bits from `SecureRandom`, as text in base64url or hex.
- Never keep the ids themselves: who steals the memory or the table could use them all. Keep only their **SHA-256**. The tests look into the fields of your object.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
