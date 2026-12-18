Report outcomes and trends, in words the board reads, not scanner counts.

| Function | Returns |
| --- | --- |
| `coverage(assets)` | for each control in `CONTROLS` (`owner`, `mfa`, `secret_scanning`), the percentage of assets where it is set (truthy), 1 decimal; all 0.0 with no assets |
| `kev_exposure(findings, assets, today)` | `(id, days open)` for each open KEV finding on an internet-facing asset (a finding names its `asset` by id), longest open first, then by id |
| `csf_gaps(controls)` | `{"covered": {function name: number of controls}, "gaps": [function names]}`, both in the order of `CSF_FUNCTIONS`; a control lists its functions by code in `csf`, and an unknown code is a `ValueError`: `x: unknown CSF function XX` |
| `trend(previous, current)` | for each metric in both months that changed, by name: `kev_open: 4 -> 6 (worse)`; for metrics ending in `_days` or `_open` lower is better, for the rest higher is better |

> [!NOTE]
> "We fixed 1,200 findings" measures the scanner. "Critical exploited vulnerabilities on the
> internet now stay open 5 days instead of 9" measures risk, and that is the one to report.
