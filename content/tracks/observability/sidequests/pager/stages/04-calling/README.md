A message that nobody reads is not a page. This stage calls people.

**`Escalation(steps, send, retries=3, backoff=10, rounds=2)`**. The steps are `{"to": "primary", "wait": 300}`: whom to call, and how many
seconds to wait for an answer. `send(to, text)` is given to you. It failed if it returns `False` or raises **any** exception.

| Method | Does |
| --- | --- |
| `open(key, text, now)` | starts an incident and calls the first step at once. Returns `False`, and does nothing, if `key` is open; a resolved one can be opened again, with an empty log |
| `tick(now)` | does everything that is due |
| `ack(key, who, now)` | somebody took over: nobody else is called. `True` if it was `calling` or `unanswered`, otherwise `False` |
| `resolve(key, now)` | the problem is over. `False` if unknown or already resolved |
| `state(key)` | `calling`, `acknowledged`, `unanswered`, `resolved`, or `None` if unknown |
| `log(key)` | what happened, as a list of `(time, event)` |

- **Delivered:** the next step is due `wait` seconds later.
- **Failed:** try the same person again after `backoff` seconds, then twice as long, and so on, up to `retries` more times. If all fail, go to
  the next step **immediately**, in the same tick.
- After the last step comes the first one again, until there have been `rounds` rounds. After the wait of the very last step the incident is
  `unanswered`.
- Events: `sent to primary`, `failed to reach primary`, `acknowledged by ana`, `nobody answered`, `resolved`. The time is the `now` of the call.
- One incident with a broken provider must not stop the others.

**`DeadMan(sources, limit, now)`** watches heartbeats, such as an alert that always fires. `beat(source, now)` records one; a new source is
watched from then on. `check(now)` returns what changed since the last check, sorted by source: `("lost", source)` when the last beat is more
than `limit` seconds old, and `("back", source)` when a lost one has sent a beat again. Each is told once. The expected sources count as
seen at the start, so that one which **never** sends anything is noticed too.

> [!IMPORTANT]
> Run the dead man's switch somewhere else than the monitoring it watches. When both are on the machine that died, neither tells you.
