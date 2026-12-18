The shadow says the candidate answers well. Whether users are better off is a question for an
experiment: half the users get the candidate, and you compare the share of resolved
conversations.

| Name | Does |
| --- | --- |
| `sample_size(p_base, mde)` | users per arm to detect an absolute lift of `mde` over a rate `p_base`, at 5% two-sided significance and 80% power, rounded up (formula below); a `ValueError` unless `0 < p_base < p_base + mde < 1` |
| `srm_p_value(n_a, n_b, share_a=0.5)` | the p-value of a chi-square test with one degree of freedom that the arms match the planned share: `erfc(√(χ²/2))`, 6 decimals |
| `compare_rates(successes_a, n_a, successes_b, n_b)` | a `Comparison(diff, p_value, low, high)` for B minus A: the difference, the two-sided p-value of the pooled z test, and the 95% interval with the unpooled standard error, all to 4 decimals |
| `decide(experiment, planned_per_arm)` | a decision (below) for `{"primary": (sa, na, sb, nb), "guardrails": {name: (sa, na, sb, nb)}}`, where guardrails count bad outcomes such as complaints |

**`sample_size`**, with `Z_ALPHA` and `Z_POWER` given, p₁ = p_base, p₂ = p_base + mde and p̄ their
mean:
`n = (Z_ALPHA·√(2p̄(1−p̄)) + Z_POWER·√(p₁(1−p₁) + p₂(1−p₂)))² / mde²`

**`decide`** goes down this list and returns the first that applies:

1. `invalid: sample ratio mismatch` when the primary arms' SRM p-value is below 0.001;
2. `keep running` while either arm has fewer users than planned;
3. `stop: <name> got worse` for the first guardrail, by name, that is higher in B with a p-value
   below 0.05;
4. `ship` or `stop: primary got worse` when the primary differs with a p-value below 0.05;
5. `no difference`.

> [!WARNING]
> Deciding before the planned size, because the p-value happened to dip below 0.05 on Tuesday,
> is how A/B tests ship nothing at all with confidence. Size first, then wait.
