Many failures are silent: the answer arrives, it is just wrong. Read them from the records you
log for every call, and plan what happens when a call fails.

**`failure_modes(record)`** lists the failures of one call record, in this order:

| Mode | Signal in the record |
| --- | --- |
| `truncation` | `stop_reason` is `max_tokens` |
| `refusal` | `stop_reason` is `refusal`, or the `output` matches `REFUSAL` |
| `format` | `parse_ok` is `False` |
| `tool errors` | at least half of the `tool_calls` failed (`tool_errors`) |
| `loop` | the same tool call (name and input) three times or more |
| `empty` | the model ended its turn (`end_turn`) with blank `output` |

**`failure_rates(records)`** groups records by `version`, sorted. For each version it gives
`runs` and the share of runs with each mode that occurred, 3 decimals, modes sorted.

**`Fallbacks(steps, validate_answer, degraded, threshold=3, cooldown=30.0, now=None)`** tries
`steps`, a list of `(name, step)` pairs, in order:

- **Calling a step:** `step(request, errors)` gets the errors of the last invalid answer, so a
  retry can fix them.
- **Failure:** a step that raises, or whose answer `validate_answer` finds errors in, has
  failed. The path records `name: error (message)` or `name: invalid (errors joined by "; ")`.
- **Success:** the first valid answer is returned as `(answer, path)`, with `name: ok` last in
  the path.
- **Last resort:** when every step fails, the result is `(degraded, path + ["degraded"])`.

Each step has a **circuit breaker**:

- After `threshold` failures in a row, it opens. The step is skipped (`name: circuit open`)
  until `cooldown` seconds have passed on `now()`.
- Then it is tried again, half-open: one more failure opens it again at once, and a success
  closes it.

> [!NOTE]
> The fallback model and the degraded answer are decided and evaluated before the incident. The
> breaker is what keeps a provider that is down from adding its timeout to every request.
