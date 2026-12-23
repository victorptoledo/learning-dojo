```toml
[[slo]]
name = "checkout"
service = "shop"
owner = "team-payments"
objective = 99.9          # percent
window_days = 28          # optional, 30
kind = "events"           # optional; or "slices"
min_bad = 20              # optional, 1; used in stage 3
```

`load_spec(text)` returns a dict from name to `Slo`, in the order of the file. The starter has the dataclass. `Slo.allowed` is the share that may
be bad: 0.001 for 99.9, rounded to 9 decimals.

If anything is wrong, raise `SpecError` with **all** the problems in `errors`, a list of texts. Each starts with the name of the objective and a colon, or with
`slo 2:` (its position, from 1) if it has no name that is a non-empty text. For each objective, in this order:

| Field | Problem |
| --- | --- |
| `name` | `name must be lower case words with hyphens`, for example `checkout-eu2`; it begins with a letter |
| `service`, `owner` | `service is missing`, `owner is missing`: absent, blank or not text |
| `objective` | `objective must be a percentage between 0 and 100, both excluded` |
| `window_days` | `window_days must be a whole number from 1 to 90` |
| `kind` | `kind must be events or slices` |
| `slice_good` | with `slices`: `slice_good must be a percentage above 0 when kind is slices` (at most 100). With `events`: `slice_good is only for slices` |
| `min_bad` | `min_bad must be a whole number from 1` |
| others | `unknown field windw_days`, in alphabetical order |
| `name` again | `the name is used twice`, for the second one, if the first was correct |

A text that is not TOML gives one error that starts with `not TOML`. A file without `[[slo]]` gives `no [[slo]] found`. In TOML `true` is no number, although
Python would take it for one.

> [!NOTE]
> An unknown field is an error, because it is nearly always a typing mistake. `windw_days = 7` that is silently ignored gives you an objective over
> 30 days that everybody believes to be over 7.
