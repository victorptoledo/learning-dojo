# The Decision Log

Practice for the *Final Exam*. A folder with decision records is worth a lot, as long as you can trust it. Then somebody replaces decision 4 with decision 9, and 4 still says "accepted". Write a check for the folder. A file looks like this:

```text
# 9. Use one database for each module

Status: Accepted
Date: 2031-05-02
Replaces: 4, 6

## Context
…
## Decision
…
## Consequences
…
```

**`static Decision parse(String text)`** reads it into `Decision(number, title, status, date, replaces)`. `status` is `PROPOSED`, `ACCEPTED`, `REJECTED` or `REPLACED` (in the file with one capital letter). The three lines can be in any order before the first `##`. `Replaces` can be missing. `replaces` is a sorted set. All three headings must be there, in this order, and each one must have some text. Otherwise: `IllegalArgumentException`.

**`static List<String> problems(List<Decision> log)`** checks them together. In the order of the numbers, and for each decision in this order:

| Text | When |
| --- | --- |
| `9 is there twice` | two have the same number (then nothing else for this number) |
| `9 comes after a gap: 8 is missing` | the number before it does not exist. The first one is 1 |
| `9 is older than 8` | the date is before the date of the number before it |
| `9 replaces 40, which does not exist` | |
| `9 replaces 12, which is newer` | the number is not smaller |
| `4 must have the status Replaced: see 9` | an **accepted** decision replaces it. With several: the smallest number |
| `4 has the status Replaced, but by what?` | no accepted decision replaces it |

**`static List<Decision> inForce(List<Decision> log)`** returns what is true today: the accepted ones that no accepted one replaces, by number.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
