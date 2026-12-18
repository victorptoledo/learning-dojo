Every call costs money. Add accounting, a budget and a cache.

| Name | Does |
| --- | --- |
| `PRICES` | `{"large": (3.00, 15.00), "small": (0.25, 1.25)}`, dollars per million input and output tokens |
| `count_tokens(text)` | an estimate: `ceil(len(text) / 4)` |
| `cost_of(model, tokens_in, tokens_out)` | the dollars, rounded to 6 decimals |
| `BudgetExceeded` | an exception |
| `Budget(limits)` | `limits` is `{tenant: dollars}`; `.spent[tenant]`, `.spend(tenant, amount)` (rounded to 6 decimals), `.used(tenant)` (spent / limit) and `.choose(tenant)`: `"large"` below 80% used, `"small"` from 80%, `BudgetExceeded` from 100% or for an unknown tenant |
| `Cache(clock, ttl=300)` | `.get(tenant, question)` and `.put(tenant, question, answer)`; entries are per tenant, the question is compared case-folded with whitespace collapsed, and an entry is good while `clock() - stored < ttl` |
| `Assistant(models, retriever, budget, cache)` | `models` is `{"large": model, "small": model}`; `.ask(tenant, question)` returns an `Answer` |

`Answer` gains `model=""`, `cost=0.0` and `cached=False`.

`ask(tenant, question)`:

1. A cache hit returns a copy with `cached=True` and `cost=0.0`, without touching the budget.
2. Otherwise `budget.choose(tenant)` names the model (or raises before any call), a
   `Grounded` answers with it, and the cost is the sum of `cost_of` over **every** call (a
   repair costs twice), spent on the tenant's budget.
3. Answers that are not refusals go in the cache.
