The page must answer within its budget, however slow one dependency is today. The steps are
`async` functions the tests pass in. Use `asyncio`, and never wait longer than the budget allows.

**`gather_context(question, retrieve, classify, rerank, budget)`** (budget in seconds) returns a
`Context(passages, category, notes)`:

- Run `retrieve(question)` and `classify(question)` at the same time, and wait at most `budget`
  for them.
- Retrieval is required: if it is not done in time, cancel both and raise `BudgetExceeded`.
- Classification is optional: if it is late or fails, the category is `"unknown"` and the notes
  say `"classify skipped"`.
- Then, if at least `RERANK_MIN` seconds are left, `rerank(question, passages)` within what is
  left. If it runs over, keep the passages as they were and note `"rerank timed out"`. With less
  time left, do not start it, and note `"rerank skipped"`.

**`stream_answer(chunks, first_token_timeout, total_timeout)`** reads an async iterator of text
chunks and returns a `StreamResult(text, ttft, complete)`:

- `ttft` is the seconds to the first chunk, rounded to 3 decimals.
- No first chunk in time raises `FirstTokenTimeout`.
- Running past `total_timeout` returns what has arrived, with `complete` false.
- An empty stream is complete.

**`limited(calls, max_concurrency)`** awaits functions that return awaitables, never more than
`max_concurrency` at a time. It returns their results in order, with an exception in place of a
result for a call that raised. A `max_concurrency` below 1 is a `ValueError`.

> [!NOTE]
> Parallel calls cut latency only within your rate limits; `limited` is how you stay inside
> them.
