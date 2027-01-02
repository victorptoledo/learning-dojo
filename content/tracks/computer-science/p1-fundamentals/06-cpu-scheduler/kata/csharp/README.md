# CPU Scheduler (C#)

Simulate four scheduling policies on one CPU in `Scheduler.cs`, as static methods, then measure
them. The records `Job(Name, Arrival, Burst)`, `Slice(Name, Start, End)` and `Metrics` are
already written.

## Policies

Each policy takes a list of jobs and returns the **timeline**: the slices during which each job
ran, in time order. Times are integers.

| Function | Policy |
| --- | --- |
| `Fcfs(jobs)` | first come, first served: by arrival, each job runs to completion |
| `Sjf(jobs)` | non-preemptive shortest job first: whenever the CPU is free, the ready job with the smallest burst runs to completion |
| `Srtf(jobs)` | preemptive shortest remaining time first: at every moment the ready job with the least remaining time runs, so a shorter job that arrives preempts the running one |
| `RoundRobin(jobs, quantum, switchCost = 0)` | the ready queue in FIFO order, each job runs for at most `quantum`, then goes to the back of the queue |

Rules that make the timeline unique:

- **Ties**: equal arrival times keep the order of the input list. In `Sjf` and `Srtf`, equal
  bursts (or remaining times) go to the earlier arrival, then to the input order; a running job
  is not preempted by one with an *equal* remaining time.
- **Idle CPU**: when no job is ready, the CPU waits for the next arrival; no slice is recorded.
- **Merging**: when the same job keeps the CPU (it is alone, or chosen again), its slices are
  merged into one: with a quantum of 3, a job that is alone from 0 to 7 gives one slice, not
  three.
- **Round robin arrivals**: a job that arrives at the moment a quantum ends joins the queue
  **before** the preempted job.
- **Switch cost**: in `RoundRobin`, starting a job that is different from the one that just ran
  first costs `switchCost` time units, during which the CPU does no work (a gap between
  slices). There is no switch at the very start or after the CPU was idle. The next job is
  chosen before the switch; jobs that arrive during it join the queue behind it.
- **Invalid input**: an empty list, duplicate names, a negative arrival, a burst ≤ 0, a quantum
  ≤ 0 or a negative switch cost throw `ArgumentException` (or a subclass of it).

```csharp
Job[] jobs = [new("A", 0, 8), new("B", 1, 4), new("C", 2, 9), new("D", 3, 5)];
Scheduler.RoundRobin(jobs, 3);
// A 0–3, B 3–6, C 6–9, D 9–12, A 12–15, B 15–16, C 16–19, D 19–21, A 21–23, C 23–26
```

## Metrics

`Measure(jobs, timeline)` returns a `Metrics` with three dictionaries from the job name to a
time:

- `Turnaround` = completion − arrival
- `Waiting` = turnaround − burst
- `Response` = first start − arrival

It throws `ArgumentException` if the timeline does not run some job for exactly its burst. The
averages are properties of `Metrics` already.

## What the hidden tests check

The example under every policy, the tie, merge, arrival and switch rules, idle gaps, invalid
input, and hundreds of random workloads: every timeline must be valid, `Srtf` must never have a
higher average waiting time than any other policy (it is optimal), and `Sjf` must beat `Fcfs`
when all jobs arrive together.

Run the visible tests with `dotnet test`.
