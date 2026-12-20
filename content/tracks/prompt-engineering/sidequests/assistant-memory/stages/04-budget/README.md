Is the memory any good? A **probe** is a question the assistant will be asked and the notes it
needs to answer it: `Probe(query, needs)`, with `needs` a tuple of keys. Measure the memory
with probes as you would measure a prompt with test cases.

- `missing(memory, probe, now, budget)`: the needed keys that `recall` leaves out, in the
  probe's order.
- `coverage(memory, probes, now, budget)`: the share of probes with nothing missing; no probes
  is a `ValueError("no probes")`.
- `budget_for(memory, probe, now)`: the smallest budget that recalls every needed note. Because
  recall stops at the first note that does not fit, that is the cost of the ranked notes down
  to the last needed one: compute it, do not search for it. `None` when a needed note never
  ranks (expired, unknown or unrelated); `0` when nothing is needed.
- `smallest_budget(memory, probes, now)`: the budget that covers every probe (the largest of
  theirs), `None` when one cannot be covered, `0` for no probes.
- `report(memory, probes, now, budgets)`: one line per budget,
  `f"{budget:>6} tokens {coverage:>6.1%}"`, followed by ` missing: ` and the failing queries
  joined by ` | ` when there are any.

Run it on your own memory: how many tokens does the assistant need before it stops forgetting
the refund it promised?
