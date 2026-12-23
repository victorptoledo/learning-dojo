**`budget(slo, store, now)`** describes the window of the objective that ends at `now`:

| Key | Value |
| --- | --- |
| `slo` | the name |
| `sli` | the good share in percent, 4 decimals, or `None` without data |
| `good`, `total`, `bad` | counts |
| `remaining` | the share of the budget that is left, 4 decimals: 1 if untouched, and **negative** when overspent. 1 without data |
| `days_left` | `0.0` if nothing is left. Otherwise, take the burn rate of the last **3 days**: if it is above 1, `remaining × window_days ÷ burn rate`, 1 decimal; if not, `None` |
| `decision` | `no data`; `freeze` if nothing is left; `careful` if less than 25% is left or `days_left` is not `None`; otherwise `ship` |

Compare before rounding.

Some time should not count: a maintenance window that customers agreed to, or a broken probe. It is also the easiest way to cheat, so it goes on the
record:

- **`exclude(store, name, first, last, by, reason)`** takes the minutes after `first`, up to and including `last`, out of the objective, and returns the id of the
  exclusion: 1, 2, 3... It raises `ValueError` if `by` or `reason` is blank, or unless it lasts from 1 to 1440 minutes.
- **`exclusions(store, name, end, minutes)`** lists those that touch a window, by their start and then id, as dicts with `id`, `first`, `last`, `by` and `reason`.
- From then on, `window` leaves those minutes out, so burn rates, alerts and budgets do so too. The counts stay in the file, also those that are added
  later for excluded minutes. Two exclusions may overlap.

> [!IMPORTANT]
> `careful` with half the budget left is the use of a forecast: the decision to slow down comes while there is still something to protect. A gate that
> only knows `freeze` speaks after the damage.
