Decide from production numbers. A **success** is whatever you measure per user (a resolved
ticket, an accepted suggestion); A is the current prompt, B the candidate. `Z_95` (1.959964)
and `Z_POWER_80` (0.841621) are the normal quantiles for 5% two-sided significance and 80%
power.

| Name | Does |
| --- | --- |
| `wilson_interval(successes, n, z=Z_95)` | the Wilson score interval of the success rate, 4 decimals; `(0.0, 1.0)` with no data |
| `two_proportion_test(success_a, n_a, success_b, n_b)` | `(z, p)`: `z` of B's rate minus A's over the pooled standard error (3 decimals), and the two-sided p-value `erfc(|z| / √2)` (4 decimals); `(0.0, 1.0)` when the standard error is 0 |
| `sample_size(baseline, lift)` | users per arm to detect an absolute `lift`: `ceil((Z_95 + Z_POWER_80)² × (p1(1−p1) + p2(1−p2)) / lift²)` with `p1 = baseline`, `p2 = baseline + lift` |
| `decide(success_a, n_a, success_b, n_b, minimum_n, alpha=0.05)` | `keep testing` while either arm has fewer than `minimum_n` users or `p ≥ alpha`; otherwise `ship` if B is better, `roll back` if it is worse |

The Wilson interval is `(centre ± margin) / (1 + z²/n)` with `p` the rate, `centre = p +
z²/2n` and `margin = z√(p(1−p)/n + z²/4n²)`.

> [!WARNING]
> Decide the sample size before the test and do not stop at the first good p-value: peeking
> every day turns a 5% false-positive rate into something far higher.
