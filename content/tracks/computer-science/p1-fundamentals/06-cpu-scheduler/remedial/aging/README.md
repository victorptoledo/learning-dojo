# Growing Old in the Queue

Practice for *CPU Scheduler*. A CPU with **priorities** always runs the most important job. If important jobs keep coming, the others never run: they **starve**. The cure is called **aging**: a job that waits becomes more important. Write `aging.py`.

```python
class Job(NamedTuple):
    name: str
    arrival: int
    burst: int      # the ticks of CPU that it needs, at least 1
    priority: int   # a larger number is more important
```

**`run(jobs, aging)`** returns a list with one entry for each tick from 0 to the end: the name of the job that has the CPU in that tick, or `None` when nobody is there. At the start of **every** tick the CPU chooses again (it is preemptive):

- a job takes part from the tick of its arrival;
- its importance is `priority + waited // aging`, where `waited` is how many ticks it was there **without the CPU since it last ran** (or since it arrived). `aging=0` means no aging: the importance is always the `priority`;
- the most important job runs. With the same importance: the one that arrived first, and then the first name in the alphabet.

**`longest_wait(jobs, aging)`** returns a dict: for each name, the longest number of ticks in one piece that the job was there without the CPU.

**`starving(jobs, aging, limit)`** returns the sorted names of the jobs that waited longer than `limit` in one piece.

With `aging=0` and a new important job every tick, the small job runs when all others are gone. With `aging=3` it gets its tick in between.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
