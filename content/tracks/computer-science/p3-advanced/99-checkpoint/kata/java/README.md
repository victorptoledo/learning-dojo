# Model Checker (Java)

Testing a concurrent program runs a few interleavings and hopes. A **model checker** runs *all*
of them: it treats the program as a finite automaton whose states are snapshots of the whole
machine and whose transitions are single atomic steps of one thread, explores every reachable
state once, and reports the shortest schedule that breaks a rule. This is how TLA+, SPIN and
Java PathFinder find the race that shows up once a month in production.

Write `Checker.java`. A program is a list of threads; a thread is a list of instructions.
Shared variables start with the values you are given; registers are private to a thread and
start at 0; locks start free.

## The instructions

The instructions are the records of the sealed interface `Instr`. An `Operand` is a number,
`lit(1)`, or one of the thread's registers, `reg("r")`.

| Instruction | Effect (one atomic step) |
| --- | --- |
| `Load(register, variable)` | register = variable |
| `Store(variable, operand)` | variable = operand |
| `Assign(register, operand)` | register = operand |
| `Add(register, operand)` | register = register + operand |
| `Cas(register, variable, expected, replacement)` | if variable equals expected: variable = replacement and register = 1; else register = 0 |
| `Lock(name)` | takes the lock; the thread **cannot run** while another thread, or itself, holds it |
| `Unlock(name)` | releases the lock; releasing a lock the thread does not hold is a `ProgramException` |
| `Jump(target)` | continues at instruction target |
| `JumpIf(register, comparison, operand, target)` | if the comparison (a constant of `Comparison`) of register and operand holds, continues at target, else at the next instruction |
| `Critical()` | does nothing; marks the critical section |

A thread whose program counter equals the length of its code has **finished**. Every other
instruction moves the program counter to the next one. Note that `count++` really is three
instructions: a load, an add and a store.

## What to write

`State` and `Report` are given. A `State` is a record of immutable lists and maps, so two equal
snapshots are equal and have the same hash code, whatever order the values were written in.

- `validate(threads, shared)` throws `IllegalArgumentException` naming the thread and the
  instruction (`"thread 1, instruction 3: ..."`) for a load, store or cas on a variable that is
  not in `shared` and for a jump target outside 0..length of the thread (jumping to the length
  finishes the thread). The compiler already rejects unknown instructions and wrong operands.
- `initialState(threads, shared)`, `enabled(threads, state)` (the threads that are neither
  finished nor waiting for a lock, in increasing order), `step(threads, state, thread)` (the
  next state, without changing the given one) and `isFinal(threads, state)`.
- `replay(threads, shared, schedule)` runs a list of thread numbers from the initial state and
  throws `IllegalArgumentException` when one of them is not enabled at its turn.
- `mutualExclusion(threads)` returns an invariant: a function from a state to `true` when at
  most one thread is at a critical instruction.
- `explore(threads, shared, invariant, maxStates)` validates the program, then visits every
  reachable state exactly once and returns a `Report` (the shorter overloads are there
  already):
  - `states`: how many distinct states are reachable (the initial one included);
  - `finals`: the reachable states where every thread has finished;
  - `violation`: a **shortest** schedule that reaches a state breaking the invariant, or whose
    last step is a program error; empty if there is none;
  - `deadlock`: a **shortest** schedule that reaches a state where some thread has not finished
    and no thread can run; empty if there is none.

Exploring never stops at a violation. When more than `maxStates` states are reachable it throws
`StateSpaceTooLargeException` instead of running out of memory.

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

Run the visible tests with `mvn test` or from your IDE.
