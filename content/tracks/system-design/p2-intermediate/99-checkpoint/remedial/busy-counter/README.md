# The Busy Counter

Practice for *Checkpoint 2*. One video goes viral. Every like is `UPDATE videos SET likes = likes + 1` on the **same row**, so all likes wait in one line. And every viewer wants to see the number. Write `BusyCounter`, which solves both sides: it spreads the writes over many rows and lets the readers see a slightly old number.

`BusyCounter(Rows rows, int shards, Duration age, Clock clock)`:

- `void add(String video, String user, int amount)` adds to **one** of the rows `video#0` … `video#(shards - 1)` with `rows.add(row, amount)`. The number of the row is `Math.floorMod(user.hashCode(), shards)`. It does not touch the reader's number.
- `long about(String video)` is for everybody: the sum of all rows, remembered for `age`. While the number is younger than that, there is **no** read of `rows`.
- `long exact(String video)` always reads all rows, for the owner who wants the truth. The next `about` can use this number, too.
- `static String text(long count)` is what people see: `999`, `1.2K`, `15K`, `1.2M`, `340M`, `1.0B`. One decimal below 10, none from 10 on, always rounded **down**: nobody should see `1.0M` before there is a million.

`Rows` is safe for many threads; your class has to be, too.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
