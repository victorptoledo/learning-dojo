Run the candidate in the **shadow**: users always get the primary's reply, and the
candidate's answer to the same request is only graded.

| Name | Does |
| --- | --- |
| `wilson_lower(successes, trials, z=1.96)` | the lower bound of the Wilson score interval, rounded to 4 decimals; 0.0 with no trials |
| `ShadowReport` | a dataclass: `requests`, `wins`, `losses`, `ties`, `candidate_errors`, `win_rate`, `win_rate_lower` |
| `ShadowRunner(primary, candidate, grader)` | models are `f(request) -> reply`; `grader(request, primary_reply, candidate_reply)` says `"win"`, `"loss"` or `"tie"` for the candidate |
| `.handle(request)` | returns the primary's reply (its exceptions go to the caller); then calls the candidate: an exception counts as a candidate error and nothing else; otherwise grades it (any other verdict is a `ValueError`) |
| `.report()` | a `ShadowReport`; `win_rate` is wins / (wins + losses), 4 decimals, 0.0 without any; `win_rate_lower` is `wilson_lower(wins, wins + losses)` |

Wilson, with p = successes / n:
`(p + z²/2n − z·√(p(1−p)/n + z²/4n²)) / (1 + z²/n)`.

> [!TIP]
> 9 wins out of 10 is a 90% win rate, but its lower bound is 0.596: ten comparisons prove
> little. 900 out of 1000 gives 0.880. Decide on the bound, not on the rate.
