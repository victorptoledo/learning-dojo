# Undo the Trip

Practice for *Valet Key*. A trip needs a flight, a hotel and a car. Three services, three databases, no common transaction. The **saga** pattern gives every step a second one that takes it back. Write `Saga`.

A `Step` has a `name()`, `run()` and `undo()`. `new Saga(steps, journal).run()` returns a `Result` with a `State`:

- `DONE`: all steps ran, in order.
- `UNDONE`: a step threw. All steps that ran **before** it were undone, the last one first. The step that failed is not undone: it did nothing.
- `STUCK`: an `undo` threw as well, **three times** for the same step. The saga goes on with undoing the others, and a person must look at this one.

`Result(state, failed, stuck)`: `failed` is the name of the step that threw (or `null`), `stuck` is the list of names that could not be undone.

**The journal** is a list of texts on the disk. Write each line **after** the thing has happened: `ran flight`, `failed hotel`, `undone flight`, `stuck flight`. When the server crashes and starts again, `new Saga(steps, sameJournal).run()` must **go on**:

- steps with `ran` do not run again, and steps with `undone` or `stuck` are not undone again;
- after a `failed` line it never runs forward again, only back;
- a saga that is over does nothing and returns the same result.

A crash can happen after a step and before its line, so a step can run twice. This is why every step of a saga must be idempotent.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
