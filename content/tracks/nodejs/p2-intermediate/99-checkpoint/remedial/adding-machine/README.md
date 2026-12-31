# The Adding Machine

Practice for *Checkpoint 2*. A till sends its sales as text, one whole number per line, in a body that can be very long.
Write two functions in `sum.ts`:

**`sumLines(source)`** reads a readable stream line by line and resolves with `{ count, sum }`.

- Lines are trimmed; empty lines are skipped.
- A line that is not a whole number (`/^-?\d+$/`) rejects with `new BadLine(n, text)`, where `n` is the 1-based number of the
  line, empty lines included. Stop reading at that point.
- Do not keep the whole body in memory. `readline.createInterface({ input: source, crlfDelay: Infinity })` with
  `for await` gives you the lines.

**`createSumServer()`** returns an `http.Server`, not listening yet, with one route:

| Request | Answer |
| --- | --- |
| `POST /sum` | **200** `{ "count": 3, "sum": 60 }` |
| `POST /sum` with a bad line | **400** `{ "error": "line 2 is not a whole number: ten" }`, the message of `BadLine` |
| anything else | **404** `{ "error": "not found" }` |
| an error you did not expect | **500** `{ "error": "internal error" }` |

Every answer is JSON with `content-type: application/json`. Before you answer an error, call `req.resume()`: the rest of
the body is thrown away, and the client can finish sending and read the answer. Handle errors in one place, with `.catch`
in the request listener.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
