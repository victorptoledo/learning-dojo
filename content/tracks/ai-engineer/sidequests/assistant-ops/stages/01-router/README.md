Most requests do not need the largest model. Send them to a small one, and pay for the large one
only when it helps. `PRICES` gives dollars per million tokens, as `(input, output)`, for `"small"`
and `"large"`. A model is a function from text to a `Reply(text, input_tokens, output_tokens)`.

| Function | Does |
| --- | --- |
| `cost(model, reply)` | the reply's price in dollars, rounded to 6 decimals |
| `route(text, classifier)` | `"large"` for text longer than `LONG_REQUEST` characters or with a code fence (three backticks), without asking the classifier; otherwise `"large"` when `classifier(text)` (the chance the request is hard) is 0.5 or more, else `"small"` |
| `answer(text, models, classifier, validate)` | routes, asks that model, and when the small model's text fails `validate`, asks the large one too: an `Outcome(text, route, escalated, cost)` where `route` is the first choice and `cost` adds up both calls |
| `compare(texts, models, classifier, validate)` | a report as a dict: `requests`, `small` (routed small), `escalated`, `valid` (final texts that pass), `cost`, `all_large_cost` (what sending everything to the large model would cost) and `saving` (`1 - cost / all_large_cost`, 3 decimals; 0.0 with no requests) |

> [!NOTE]
> Escalation keeps quality from depending on the router being right: a wrong guess costs one
> extra call, not a bad answer. The report is how you know the router pays for itself.
