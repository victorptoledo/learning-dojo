# Ask Your Friends

Practice for *Parallel Fetch*. You want to know something and send the question to all your friends at the
same time. The **first** answer is enough: tell the others to stop.

`Answer<T>` (already written) is a sealed interface: `Found(value)`, `NobodyKnew(reasons)` or
`TooLate()`. Implement `Friends`:

1. `ask(friends, limit)`: runs every `Callable` on **its own virtual thread**, all at once.
   - The first call that returns a value gives `Found`. The others are **interrupted**, and `ask`
     returns right away.
   - A call that throws does not end the search. When **all** have thrown, the result is
     `NobodyKnew` with one reason for each friend, **in the order of the friends**: the exception's
     message. Without friends, it is `NobodyKnew` with an empty list.
   - `limit` is one deadline for the whole question. When it passes without an answer, the result is
     `TooLate`, and every call is interrupted.
2. `sentence(answer)`: `"The answer is 42"`, `"Nobody knew: busy, asleep"` or
   `"Too late"`. Use a `switch` over the sealed type, without a `default`.

> Tip: `new ExecutorCompletionService<T>(executor)` hands you the futures in the order in which they
> **finish**: `submit(call)` for each friend, then `poll(left, TimeUnit.NANOSECONDS)`, which returns
> `null` when the time runs out. `future.state()`, `future.resultNow()` and `future.exceptionNow()`
> read a future that is done. Closing an executor waits for its tasks, so interrupt them first with
> `executor.shutdownNow()`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
