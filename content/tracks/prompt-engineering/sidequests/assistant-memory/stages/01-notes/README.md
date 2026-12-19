A **note** is one durable thing worth remembering: a `key` (`customer.plan`, lower-case words
joined by `.` or `-`, matched by the given `KEY`), a one-sentence `text`, a `kind`, an
`importance` from 1 to 5, the aware datetime `at` it was learned, and its `source` (the
conversation it came from). `Note` and `KINDS` are given.

`check(key, text, kind, importance)` returns the problems, in that order, as these messages:
`bad key 'X'`, `empty text`, `unknown kind 'X'`, `importance must be 1 to 5, got X` (an `int`,
not a `bool` nor a string).

| `Memory` | Does |
| --- | --- |
| `remember(key, text, *, kind, importance, at, source)` | Strips the text and stores the note. Any problem from `check`, or a naive `at` (`the time must be an aware datetime`), is one `ValueError` with every message joined by `"; "`. A note with the same key becomes the **current version**; an `at` older than the current version's is a `ValueError` saying `newer version` |
| `get(key, *, now)` | The current version, or `None` when there is none or it **expired**: a kind's `KINDS` value is how long its notes stay active, so a task learned at `t` is gone from `t + 7 days` on |
| `history(key)` | Every version, oldest first (`[]` for none) |
| `forget(key)` | Removes the note and its history; whether there was one |
| `active(now)` | The current, unexpired notes, sorted by key |
| `save(path)` / `Memory.load(path)` | JSON `{"version": 1, "notes": [...]}` with every version, keys in order, times in ISO 8601. Written **atomically**: a temporary file in the same folder, flushed and `fsync`ed, then `os.replace`d over the target. Loading a missing file gives an empty memory; another version is a `ValueError` |

Why keep old versions? Because "the customer said they were on the Free plan" and "they moved to
Team on 3 May" are both true, and an assistant that can see the history can say so.
