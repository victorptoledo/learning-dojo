# Cgroup Check

Practice for the *Final Exam*. "The shop is slow" and "the shop restarted" often mean that a service hit its own cgroup
limit, on a server that is idle. Write `limits.sh DIR...`. Each `DIR` is the cgroup directory of a service, such as
`/sys/fs/cgroup/system.slice/shop.service`, with these files:

```text
memory.current     1010827264
memory.max         1073741824        (bytes, or the word max: no limit)
memory.events      low 0 / high 0 / max 57 / oom 3 / oom_kill 2      (one on each line)
cpu.stat           nr_periods 1000 / nr_throttled 400 / ...          (one on each line)
```

For each directory, in the order given, print the **first** line that applies. `NAME` is the last part of the path.

| Line | When |
| --- | --- |
| `NAME: killed N times for memory` | `oom_kill` is above 0 (`oom` counts something else) |
| `NAME: memory at P% of its limit` | there is a limit and `P = current * 100 / max`, rounded down, is at least 90 |
| `NAME: throttled in P% of its periods` | `nr_periods` is above 0 and `P = nr_throttled * 100 / nr_periods`, rounded down, is at least 25 |
| `NAME: ok` | otherwise |

A missing file, or a missing line in it, means that its check does not apply. Exit `1` when any service is not `ok`, and
`0` otherwise. Without arguments, or with one that is not a directory, print `usage: limits.sh DIR...` on stderr and exit
`2`, before any other output.

Tools: `basename`, `awk '$1 == "oom_kill" { print $2 }' file`, `$(( ))`, `[ -r file ]`, a function with `local` variables.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
