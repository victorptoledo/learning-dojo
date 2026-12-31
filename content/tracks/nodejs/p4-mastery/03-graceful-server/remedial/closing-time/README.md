# Closing Time

Practice for *Graceful Server*. Its two ideas, each in a small function and without a server. Write them in `closing.ts`.

**1. Who did it?** `createAudit(write)` returns an object with two methods:

- `runAs(user, work)` calls `work()` and returns its result. Everything that `work` calls, also later and after an `await`,
  belongs to that user;
- `log(action)` calls `write("<user>: <action>")`, or `write("system: <action>")` outside every `runAs`.

Use an `AsyncLocalStorage` from `node:async_hooks`. A simple variable would fail as soon as two users overlap: the second one
changes it while the first one waits. A `runAs` inside another one uses the inner user, and then the outer one again.

**2. The right order.** `closeAll(resources, timeoutMs)` closes a list of `{ name, close }`, where `close` may return a
promise.

| Rule |
| --- |
| in the **reverse** order of the list, one after another: what was opened last depends on what was opened first |
| a `close` that throws or rejects does not stop the others |
| a `close` that needs more than `timeoutMs` counts as failed, and the next one starts |
| resolves with a list in closing order: `{ name, ok: true }`, or `{ name, ok: false, reason }` with the error's message, or `timed out after <ms> ms` |
| leaves no timer behind |

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
