Concurrent bugs hide in rare interleavings. Find them all, by brute force.

A **thread** is a list of atomic steps `(label, guard, action)`:

- `guard(shared, local)` says whether the step can run now (`None`: always). A lock is a step
  guarded by "not held"; a wait is a step whose guard is the condition.
- `action(shared, local)` changes the shared dict and the thread's own `local` dict (`None`:
  nothing).

| Name | Does |
| --- | --- |
| `Report(finals, deadlock, violation, states)` | a dataclass |
| `explore(threads, shared, invariant=None)` | explores every interleaving breadth first and returns a `Report` |

A state is each thread's position, the shared dict and each thread's locals (every local dict
starts empty). From a state, every thread that has steps left and whose next step's guard holds
can take that step, in thread order. Never explore a state twice.

| Field | Means |
| --- | --- |
| `finals` | the set of shared dicts, as sorted tuples of items, of the states where every thread finished |
| `deadlock` | the trace to the first state found where threads have steps left but none can move, or `None` |
| `violation` | the trace to the first state found where `invariant(shared, positions)` is false, or `None` |
| `states` | how many distinct states were seen, the start included |

A trace is the list of `(thread index, label)` steps from the start. Breadth first, the first
trace found is a shortest one: the counterexample you want to read.

> [!NOTE]
> This is what TLA+, SPIN and Java PathFinder do at scale. The state space grows exponentially
> with threads and steps: that is the state explosion problem.
