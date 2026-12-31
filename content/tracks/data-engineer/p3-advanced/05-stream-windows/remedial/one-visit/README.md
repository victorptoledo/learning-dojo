# One Visit

Practice for *Event-Time Windows on a Stream*. Windows of 60 seconds do not know what people do. A **session window** follows the person: clicks belong to the same visit as long as the break between two of them is shorter than `gap`. A late click can **join** two visits that looked separate. Write `Sessions(gap, lateness)` in `sessions.py`. All times are whole seconds of *event time*.

**`add(key, time) -> str`** takes a click and returns what happened:

- `"late"`: the click is ignored. The **watermark** is the highest time of all clicks (of all keys) until now, minus `lateness`. A click is late when its time is **smaller** than the watermark before this click;
- `"new"`: it begins a new session;
- `"extended"`: it is in an open session of this key now;
- `"joined"`: it has connected two sessions to one.

A session is `Session(key, start, end, clicks)`, where `end` is the time of its last click. A click belongs to a session when it is less than `gap` seconds away from it: `start - gap < time < end + gap`. So a click in the middle is `"extended"` too.

**`closed() -> list[Session]`** returns the sessions that are finished, and forgets them: nothing that is not late can reach them any more. That is so when `end + gap <= watermark`. They are sorted by `end`, then by `key`. Each session comes out exactly once.

**`open_sessions(key) -> list[Session]`**: those of one key that have not been given out, sorted by start.

An important detail: a click that is not late can arrive when an old session is finished, but not yet asked for with `closed()`. With the rules above it can never belong to it. Think about why.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
