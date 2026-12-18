Make the response process enforce itself.

| Name | Does |
| --- | --- |
| `Incident(id, opened_at)` | starts in `detected`; `.state`, `.severity`, `.owner`, `.history` (a list of `(state, at, actor)`, the first one with actor `None`) |
| `.advance(to, actor, at, evidence=None)` | moves to the next state, or raises `PlaybookError` |
| `.entered(state)` | when that state was entered, or `None` |
| `.durations()` | minutes spent in each state that has been left, keyed by state |
| `.containment_breached(now)` | whether containment took (or, not done yet, is taking at `now`) longer than the severity allows from detection: critical 4 h, high 24 h, medium 72 h, low 168 h; `False` before triage |

The states, in the only order allowed: `detected`, `triaged`, `contained`, `eradicated`,
`recovered`, `closed`. Anything but the next one fails with "from X the next state is Y". Each
needs evidence that is present and not empty, or fails with "S needs field, field":

| State | Evidence |
| --- | --- |
| `triaged` | `severity` (one of the four, else "unknown severity"), `owner`: both are kept |
| `contained` | `actions` |
| `eradicated` | `root_cause` |
| `recovered` | `verified_by` |
| `closed` | `lessons` |

A time earlier than the last step fails ("time cannot go backwards"). A critical or high incident
must be closed by someone other than its owner ("someone other than its owner"): a second pair
of eyes before it is declared over.
