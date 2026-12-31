# The Blast Radius

Practice for the *Final Exam*. At 3 in the morning you learn that a session was stolen. The first question is not "who did it", it is "**what did they touch?**" The audit log has the answer. Write `blast.py`.

```python
class Event(NamedTuple):
    at: datetime         # with a time zone
    session: str
    action: str          # "read", "change", "create_session" or "login"
    target: str          # "customer/17", or the new session for "create_session"
```

**`stolen_sessions(events, first, since)`** returns a dict from each session in the hands of the attacker to the moment from which on you must not trust it. It starts with `{first: since}`. A session that a stolen session **creates** at this moment or later is stolen too, from its creation on, and so on. If a session is reached in two ways, the **earlier** moment counts. The log is not sorted.

**`report(events, first, since, until)`** returns a `Report`. It looks at the events of stolen sessions, from the moment of each session to `until`, both included:

- `sessions`: all stolen sessions, sorted: end them now;
- `read`: the customers whose data was read or changed (who can change it has seen it), sorted by their number: these people must be told;
- `changed`: the customers whose data was changed: compare them with the backup. The same order;
- `deadline`: 72 hours after `until`, the moment when you found out, when there is any customer in `read`; otherwise `None`.

A target such as `customer/17` has a whole number. Other targets, for example `invoice/3`, are not customers. Events **before** `since` are from the real owner. Do not count them: telling people about a theft that never happened does harm too.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
