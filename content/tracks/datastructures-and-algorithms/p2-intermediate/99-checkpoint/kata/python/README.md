# Build Planner (Python)

A build tool (think Maven, Gradle or Bazel) has tasks, each with a duration and a list of tasks
it **depends on**. You write `BuildPlanner`, which answers the questions such a tool asks: in
which order can the tasks run, is there a dependency cycle, when can each task finish if
everything independent runs in parallel, which chain of tasks decides the total time, and what
must be rebuilt when one task changes.

```python
plan = BuildPlanner()
plan.add_task("compile", 30)
plan.add_task("test", 60, ["compile"])
plan.add_task("docs", 20, ["compile"])
plan.add_task("package", 10, ["test", "docs"])
plan.order()  # ["compile", "docs", "test", "package"]
plan.earliest_finish("test")  # 90   (30 + 60)
plan.total_time()  # 100  (compile → test → package)
plan.critical_path()  # ["compile", "test", "package"]
plan.affected_by("compile")  # ["docs", "package", "test"]
```

## Adding tasks

`add_task(name, duration, depends_on=())`:

- A blank name, a duplicate name, a negative duration or a task that depends on itself raises
  `ValueError`. Repeated names in `depends_on` count once.
- A dependency may name a task that is added **later**. A dependency that is still unknown when
  you ask a question below makes that question raise `RuntimeError`.

## Questions

| Method | Returns |
| --- | --- |
| `order()` | every task, each after all of its dependencies. When several tasks are ready, the **alphabetically smallest** goes first, so the order is unique. A cycle raises `RuntimeError`. |
| `find_cycle()` | `None` when there is no cycle; otherwise one cycle as a list that starts and ends with the same task, where each task depends on the next: `[a, b, c, a]` means a depends on b, b on c and c on a |
| `earliest_finish(task)` | its duration plus the latest finish among its dependencies (0 for none) |
| `total_time()` | the latest finish of any task; 0 with no tasks |
| `critical_path()` | the chain that sets `total_time`, first task first. Start from the task with the latest finish and repeatedly step to the dependency with the latest finish; break ties by the alphabetically smallest name. Empty with no tasks. |
| `affected_by(task)` | every task that depends on it directly or indirectly, sorted, without the task itself |

An unknown task name passed to `earliest_finish` or `affected_by` raises `ValueError`.
`earliest_finish`, `total_time` and `critical_path` raise `RuntimeError` when there is a cycle.

## How it is graded

This is the integration kata of the Intermediate phase. The hidden tests compare every answer
with slow references on random graphs, then use builds of 50,000 tasks: long chains (a
recursive DFS hits the recursion limit), ladders where each task depends on the previous two
(an unmemoised recursion is exponential), and wide graphs (scanning all tasks for the next
ready one is quadratic).

> Tip: compute everything at once, lazily, and cache it until the next `add_task`: a reverse
> adjacency list (who depends on me), in-degrees, Kahn's algorithm with a priority queue of
> ready names, and the finish times in that order. You may use `heapq` here.
> `graphlib.TopologicalSorter` would do most of the work for you: write it yourself this time.
