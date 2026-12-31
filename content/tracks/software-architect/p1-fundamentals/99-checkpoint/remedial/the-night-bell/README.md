# The Night Bell

Practice for *Library Loans*. `Doorbell` works. But it asks the real clock, writes to the console and reads a file, all in one method. To test "a bell at three in the morning", you must get up at three. Pull the rule out of it.

You get two **ports**, written in the words of the rule, and you must not change them:

- `Chime`: `void ring(int volume)`;
- `Diary`: `void write(LocalDateTime when, String text)` and `long visitsSince(LocalDateTime time)`.

Write `Doorbell(Chime chime, Diary diary, Clock clock)` with `void press()`:

| When | What happens |
| --- | --- |
| from 07:00 until before 21:00 | `ring(10)` and the text `rang` |
| from 21:00 until before 07:00 | no ring, and the text `quiet hours` |
| at night, but it is the **third** press in 5 minutes (with this one), or a later one | somebody really needs you: `ring(3)` and the text `rang at night` |

- Every press is written into the diary once, with the time of the clock in its zone.
- For the third rule, ask the diary for the visits since 5 minutes ago (it includes exactly this time), **before** you write.
- When the diary throws a `RuntimeException`, the bell works anyway: this visit counts as the first one. A guest does not care about your disk.

Then write one **adapter**: `MemoryDiary implements Diary`, with `List<String> lines()` such as `2030-01-01T03:00 quiet hours`. The tests look at your source: in `Doorbell.java` there must be no `System.`, no `now()` without a clock and nothing from `java.io` or `java.nio`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
