When you become aware of a breach of personal data, legal clocks start. Get them right in the
first hour, because everything after is busy.

| Function | Returns |
| --- | --- |
| `working_days_end(aware_at, days, holidays)` | the end (23:59:59) of the `days`-th working day after the day of awareness, counted in Brasilia time (`BRASILIA`, UTC−3 all year since 2019), as a UTC `datetime`; weekends and the `holidays` (a set of `date`s) do not count |
| `deadlines(aware_at, affected, holidays=frozenset())` | `{regime: deadline in UTC}`, rules below; an `aware_at` without a time zone is a `ValueError` |
| `clock(deadlines, now)` | one line per regime, sorted: `gdpr: due in 10h` or `gdpr: overdue by 38h`, in whole hours |

`affected` lists the groups of people involved, each `{"country", "personal_data"}`. Only groups
with personal data start a clock:

- **`gdpr`** when any group is in the EU (`EU` is given): 72 hours after `aware_at`.
- **`lgpd`** when any group is in Brazil (`BR`): three working days, the term the ANPD's
  regulation sets.

> [!NOTE]
> The clock starts at awareness, not at the breach and not when the investigation ends. Late on
> a Tuesday in São Paulo is already Wednesday in UTC, and that moves the deadline: count in the
> regulator's calendar.
