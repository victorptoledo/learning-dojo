# Model Checker (Go)

Testing a concurrent program runs a few interleavings and hopes. A **model checker** runs *all*
of them: it treats the program as a finite automaton whose states are snapshots of the whole
machine and whose transitions are single atomic steps of one thread, explores every reachable
state once, and reports the shortest schedule that breaks a rule. This is how TLA+, SPIN and
Java PathFinder find the race that shows up once a month in production.

Write `checker.go`. A program is a list of threads; a thread is a list of instructions. Shared
variables start with the values you are given; registers are private to a thread and start at
0; locks start free.

## The instructions

The instructions are the structs that implement `Instr`. An `Operand` is a number, `Lit(1)`, or
one of the thread's registers, `Reg("r")`.

| Instruction | Effect (one atomic step) |
| --- | --- |
| `Load{Register, Variable}` | register = variable |
| `Store{Variable, Operand}` | variable = operand |
| `Assign{Register, Operand}` | register = operand |
| `Add{Register, Operand}` | register = register + operand |
| `Cas{Register, Variable, Expected, Replacement}` | if variable equals expected: variable = replacement and register = 1; else register = 0 |
| `Lock{Name}` | takes the lock; the thread **cannot run** while another thread, or itself, holds it |
| `Unlock{Name}` | releases the lock; releasing a lock the thread does not hold is a program error (`ErrProgram`) |
| `Jump{Target}` | continues at instruction target |
| `JumpIf{Register, Comparison, Operand, Target}` | if the comparison (`Equal`, `NotEqual`, `Less` or `GreaterOrEqual`) of register and operand holds, continues at target, else at the next instruction |
| `Critical{}` | does nothing; marks the critical section |

A thread whose program counter equals the length of its code has **finished**. Every other
instruction moves the program counter to the next one. Note that `count++` really is three
instructions: a load, an add and a store.

## What to write

`State` and `Report` are given. A `State` has slices and maps, so it cannot be a map key. Its
method `Key` is given: two equal snapshots have the same key, whatever order the values were
written in.

- `Validate(threads, shared)` returns an error naming the thread and the instruction
  (`"thread 1, instruction 3: ..."`) for a load, store or cas on a variable that is not in
  `shared`, for an unknown comparison and for a jump target outside 0..length of the thread
  (jumping to the length finishes the thread). The compiler already rejects unknown
  instructions and wrong operands.
- `InitialState(threads, shared)`, `Enabled(threads, state)` (the threads that are neither
  finished nor waiting for a lock, in increasing order), `Step(threads, state, thread)` (the
  next state or an error that wraps `ErrProgram`, without changing the given one) and
  `IsFinal(threads, state)`.
- `Replay(threads, shared, schedule)` runs a list of thread numbers from the initial state and
  returns an error when one of them is not enabled at its turn.
- `MutualExclusion(threads)` returns an invariant: a function from a state to `true` when at
  most one thread is at a critical instruction.
- `Explore(threads, shared, invariant, maxStates)` validates the program, then visits every
  reachable state exactly once and returns a `Report` (a nil invariant always holds):
  - `States`: how many distinct states are reachable (the initial one included);
  - `Finals`: the reachable states where every thread has finished;
  - `Violation`: a **shortest** schedule that reaches a state breaking the invariant, or whose
    last step is a program error; nil if there is none;
  - `Deadlock`: a **shortest** schedule that reaches a state where some thread has not finished
    and no thread can run; nil if there is none.

Exploring never stops at a violation. When more than `maxStates` states are reachable it
returns an error that wraps `ErrTooManyStates` instead of running out of memory.

## What the grading tests check

- Every instruction, the messages of the validation, which threads are enabled, steps and
  replays.
- The lost update of `count++`, the same counter behind a lock and with a compare-and-swap
  loop.
- Deadlock with two locks taken in opposite orders, and the fix by lock ordering.
- A naive "check a flag, then set it" lock that breaks mutual exclusion, and Peterson's
  algorithm, which keeps it with no deadlock.
- That every schedule reported is as short as possible and really reproduces the problem.
- Exact state counts (repeated states are merged), a program 12,000 states deep (do not
  recurse), a state space of about 16,000 states explored in a few seconds, and the limit on
  the number of states.

> Tip: breadth-first search gives shortest schedules for free if you remember, for every new
> state, the state and the thread it came from, and check each state the moment you first reach
> it. Rebuild the schedule by walking those parents back to the start.

Run the visible tests with `go test ./...`.
