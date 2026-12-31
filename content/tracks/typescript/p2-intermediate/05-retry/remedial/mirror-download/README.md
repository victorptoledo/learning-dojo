# Mirror Download

Practice for *Retry*. Write three helpers in `mirrors.ts`.

| Function | Does |
| --- | --- |
| `messageOf(error: unknown)` | The `message` of an `Error`, a string as it is, and `"unknown error"` for anything else |
| `firstOk(tasks)` | Calls the tasks **one after another** and resolves with the first result. Later tasks are never called. When all of them fail (or there are none), it rejects with an `AggregateError` whose `errors` holds every error in order and whose message is `"all failed: <messages joined by '; '>"` |
| `poll(check, { attempts, delayMs, wait })` | Calls `check()` until it resolves to something other than `undefined`, and resolves with that value. Between two calls it awaits `wait(delayMs)`. After `attempts` calls without a value it rejects with `new Error("not ready after <attempts> attempts")`, without a last wait. An error from `check` rejects at once |

`wait` is optional and defaults to a real pause built with `setTimeout`. The tests pass a fake one
to record the pauses.

```ts
await firstOk([() => fetchFrom("a"), () => fetchFrom("b")]);
await poll(() => report("42"), { attempts: 5, delayMs: 200 });
```

A `catch` variable is `unknown`: use `messageOf` to read it. A task may also throw before it
returns a promise; `await task()` inside `try` covers both cases.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
