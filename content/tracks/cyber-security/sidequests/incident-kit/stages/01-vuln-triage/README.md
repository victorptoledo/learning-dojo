Scanners find more than anyone can fix. Rank by what attackers do, not by the score alone.

A **finding** is a dict: `id`, `cvss` (0 to 10), `epss` (the probability of exploitation in the
next 30 days, 0 to 1), `kev` (in CISA's Known Exploited Vulnerabilities catalog), `reachable` (the
vulnerable code can run), `internet_facing`, `asset_tier` (1 for the crown jewels), `found` (a
`date`) and `fixed` (a `date`, or `None` while open).

**`priority(finding)`**, checked in this order:

1. A `cvss` or `epss` out of range is a `ValueError`: `x: cvss 11 is not between 0 and 10`.
2. Not reachable: `P4`, whatever the rest says.
3. In KEV and internet-facing: `P1`.
4. In KEV, or `epss` 0.5 and up, or `cvss` 9 and up on an internet-facing asset: `P2`.
5. `cvss` 7 and up, or `epss` 0.1 and up: `P3`.
6. Otherwise `P4`.

On a tier 1 asset, `P3` and `P4` move up one level. Nothing moves up to `P1` this way: only
exploitation in the wild does that.

| Function | Returns |
| --- | --- |
| `due(finding)` | `found` plus `SLA_DAYS` for its priority |
| `plan(findings, today, exceptions=None)` | one dict per finding, `id`, `priority`, `due` and `status`, sorted by priority, then due date, then id |
| `days_to_fix(findings)` | per priority, sorted, the median days from `found` to `fixed` over fixed findings, 1 decimal |

The `status` is the first of these that applies:

- `fixed`;
- `excepted until 2027-01-31`, for an exception that is valid today;
- `overdue 16 days`;
- `due in 4 days`.

`exceptions` maps an id to `{"until", "approved_by", "reason"}`. An exception counts only with an
approver and a reason, and only until its date.

> [!NOTE]
> A KEV entry on an internet-facing system beats a CVSS 9.8 in code that never runs. Exceptions
> with an expiry date are how a program says "not now" without saying "never".
