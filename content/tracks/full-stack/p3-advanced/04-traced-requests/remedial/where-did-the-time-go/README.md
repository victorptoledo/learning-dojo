# Where Did the Time Go?

Practice for *Traced Requests*. The page is slow. Is it the database, the template or the network? The browser can show it, when the server sends one header:

```text
Server-Timing: db;dur=52.4;desc="3 calls", render;dur=8
```

Write in `timing.ts`:

- **`withTimings(work, now?)`** runs `work` (it returns a promise) and gives `{ result, header }`. `now` returns milliseconds. It is `performance.now` when nobody says anything else.
- **`measure(name, work)`** runs `work` and adds its time to the request that is running **now**. It returns the result of `work`. It finds the request with an `AsyncLocalStorage`, so nobody must hand anything through ten functions. Outside of `withTimings` it only runs `work`.

`work` in `measure` can return a value or a promise, and `measure` returns the same kind: a value stays a value.

The header:

- The names are in the order of their first **start**.
- `dur` is the sum of the times, rounded to one digit after the point, without a `.0` at the end.
- With more than one call: `;desc="3 calls"`.
- Nothing measured: an empty text.
- When the work fails, by an exception or a rejected promise, its time counts too, and the error goes on.
- A name must be a *token*: letters, digits, `-` and `_`. Another name throws a `RangeError` before the work begins. (Everybody can read this header: no secrets in the names.)

A call that is still running when `withTimings` is done is not in the header.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
