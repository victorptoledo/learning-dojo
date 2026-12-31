# Door Log

Practice for *Log Report*. Write `doors.sh FILE`. Each line of `FILE` is one use of a door:

```text
08:01 ada front
08:03 bruno front
08:15 ada lab
```

(time, person, door, with one space between them). Print exactly three lines:

```text
people: 2
first: 08:01
busiest: front 2
```

| Line | Meaning |
| --- | --- |
| `people` | how many **different** people |
| `first` | the earliest time; the lines are **not** always in order |
| `busiest` | the door used most, and how often; equal doors: the first in alphabetical order |

Errors go to **stderr**:

- not exactly one argument: `usage: doors.sh FILE`, exit `2`;
- a file that cannot be read: `doors.sh: cannot read FILE`, exit `1`.

The tests never give an empty file. `sample.log` is in the kata folder to try.

Tools: `cut -d' ' -f2`, `sort -u`, `wc -l`, `head -n 1`, `uniq -c` (needs sorted lines), `sort -k1,1nr -k2,2`,
`read -r count door`, `>&2`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
