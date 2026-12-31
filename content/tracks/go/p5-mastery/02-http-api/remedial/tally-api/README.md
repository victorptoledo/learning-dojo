# Tally API

Practice for *To-do API*. Serve named counters over HTTP in `tally.go`. `Tallies`, `writeJSON` and
`writeError` are given.

**`Tallies`** is used by many requests at once, so every method locks `t.mu`. Its zero value works.
`Add(name, by)` adds to a counter (a new one starts at 0) and returns the new value; `Get(name)`
returns the value and whether the counter exists; `Delete(name)` reports whether it existed.

**`NewHandler(tallies)`** returns a mux with these routes:

| Route | Answers |
| --- | --- |
| `GET /tallies/{name}` | 200 with `{"name": "tea", "value": 3}`, or **404** |
| `POST /tallies/{name}` | Adds and answers 200 with the new value. The body is `{"by": 5}`; an **empty body**, or `{}`, adds 1. A body that is not JSON, or a `by` that is not a whole number, gives **400** and changes nothing. `{"by": 0}` is allowed and adds 0 |
| `DELETE /tallies/{name}` | **204** without a body, or **404** |

A wrong method must get **405** from the mux itself: write the method in the pattern. Every 400 and
404 is JSON, `{"error": "..."}`, which is what `writeError` does.

A missing `by` and `"by": 0` are different: decode into a pointer. The decoder returns `io.EOF` for
an empty body.

Tools: `mux.HandleFunc("GET /tallies/{name}", ...)`, `r.PathValue`, `json.NewDecoder(r.Body)`,
`errors.Is(err, io.EOF)`, `sync.Mutex`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
