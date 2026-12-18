Catch bad data before its consumers do.

| Name | Does |
| --- | --- |
| `volume_anomalies(counts, window=7, threshold=3.5)` | `(index, count, score)` for each day from `window` on whose robust score against the `window` days before it is beyond `threshold` (in absolute value) |
| `schema_drift(old, new)` | for `{column: type}` schemas: `{"added", "removed", "retyped", "breaking"}` |
| `psi(expected, actual)` | the population stability index of two histograms (`{bucket: count}`), 4 decimals |
| `drift_level(value)` | `stable` below 0.1, `moderate` below 0.25, `significant` from there |

**Robust score:** with the median `m` of the window and the median absolute deviation
`MAD` (the median of `|x − m|`), the score is `0.6745 × (count − m) / MAD`, 2 decimals. With a
`MAD` of 0, it is 0.0 for a count equal to `m` and infinity with the count's sign otherwise.
Medians and MAD are not pulled around by the very outliers you are looking for, as a mean and
a standard deviation are.

**Schema drift:** `added` and `removed` are sorted column names, `retyped` sorted
`(column, old type, new type)`; `breaking` when anything was removed or retyped.

**PSI:** over every bucket of either histogram, with `e` and `a` the bucket's share of each
total (a share of 0 counts as 0.0001), the sum of `(a − e) × ln(a / e)`. An empty histogram is a
`ValueError`.
