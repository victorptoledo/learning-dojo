# Parking Spots

Practice for *Job Queue*. Many drivers ask for a spot at the same time. `fixture/01_parking.sql` creates:

```text
spots (id, level, charger boolean, plate, taken_until timestamptz)
```

A spot is **free** when `plate` is NULL. "Now" is `TIMESTAMPTZ '2026-11-15 12:00+00'` in every file.

Write **one statement** in each file:

| File | Does | Returns |
| --- | --- | --- |
| `claim.sql` | The car `AA-11-BB` takes a free spot **with a charger**: the lowest `level`, then the lowest `id`. Set `plate`, and `taken_until` to now + 2 hours. A spot that another session has locked must be **skipped, not waited for** | `id`, `level` (no row when there is none) |
| `extend.sql` | The car in spot 4 stays 1 hour longer than its current `taken_until`, but **only if** it is still `CC-33-DD` and its time has not run out | `id`, `taken_until` (no row when nothing changed) |
| `release.sql` | Frees every spot whose `taken_until` is before now: `plate` and `taken_until` become NULL | `id` of each spot |

Why one statement? With a `SELECT` and then an `UPDATE`, two drivers can read the same free spot before either
of them writes.

> [!TIP]
> `UPDATE spots SET ... WHERE id = (SELECT id FROM spots WHERE ... ORDER BY ... LIMIT 1 FOR UPDATE SKIP LOCKED)
> RETURNING ...`. Conditions in the `WHERE` of an `UPDATE` are checked at the moment of the write, so
> `extend.sql` needs no `SELECT`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
