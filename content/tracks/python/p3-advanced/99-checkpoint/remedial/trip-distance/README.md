# Trip Distance

Practice for *Checkpoint 3*. Write `trips.py`: one value type, one async function and one fast
function.

**`Distance(metres)`** is a frozen dataclass around an `int`. Add:

| Operation | Result |
| --- | --- |
| `a + b` | A new `Distance` |
| `sum([a, b])` | Works, although `sum` starts from the int `0` |
| `a < b` (and `<=`, `>`, `>=`) | Compares the metres |
| `str(a)` | `"850 m"` below 1000 metres, otherwise kilometres with one decimal: `"12.3 km"` |

`a + 5` and `a < 5` must end in a `TypeError`. Do not raise it: return `NotImplemented` and let
Python do it. (Only the int `0` from `sum` is accepted, on the **left**.)

**`shortest(route, planners)`** is a coroutine. A `Planner` is any object with
`async def distance(route) -> Distance` (the `Planner` protocol is already written; nobody
inherits from it). Ask every planner **at the same time** and return the shortest distance.
Planners that raise an `Exception` are ignored; if none answers, raise `LookupError`.

**`shared_stops(first, second)`** returns the stops of `first` that are also in `second`, in the
order of `first`, each once. Two lists of 40,000 stops must take well under a second, so do not
search a list inside a loop.

Tools: `__add__`, `__radd__`, `__lt__` with `functools.total_ordering`, `__str__`,
`asyncio.gather(..., return_exceptions=True)`, `set`, `dict.fromkeys`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
