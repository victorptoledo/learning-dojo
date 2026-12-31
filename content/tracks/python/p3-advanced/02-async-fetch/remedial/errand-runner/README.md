# Errand Runner

Practice for *Async Fetch*. An *errand* is an async function that takes no arguments. Write three
coroutines in `errands.py`, each around one asyncio tool.

| Coroutine | Tool | Behaviour |
| --- | --- | --- |
| `run_limited(errands, limit)` | `asyncio.Semaphore` | Runs every errand concurrently, **at most `limit` at the same time**, and returns the results in input order. A `limit` below 1 raises `ValueError` |
| `run_or_default(errand, seconds, default)` | `asyncio.timeout` | Returns the errand's result, or `default` when it takes longer than `seconds`; the late errand is cancelled. If the errand itself raises, the exception propagates |
| `run_together(errands)` | `asyncio.TaskGroup` | Runs every errand concurrently and returns the results in input order. If one fails, the others are cancelled and the failures are raised as an `ExceptionGroup` |

```python
async def tea(): return "tea"
async def slow(): await asyncio.sleep(10)

await run_limited([tea, tea], limit=1)      # ["tea", "tea"]
await run_or_default(slow, 0.01, "late")    # "late"
await run_together([tea, tea])              # ["tea", "tea"]
```

An errand is a function: `errand` is the function, `errand()` is the coroutine, and
`await errand()` runs it.

Two hints. The semaphore must be held **while the errand runs**, so wrap each errand in a small
coroutine. A task's result is `task.result()` once its group has ended.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
