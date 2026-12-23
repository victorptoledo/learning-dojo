Two reasons not to send a message: somebody said so (a **silence**), or a larger problem explains it (**inhibition**).

**`matches(matchers, labels)`**: matchers are strings such as `severity="critical"`, `service!="web"`, `route=~"/pay.*"` and
`env!~"dev|test"`. All must hold. Regular expressions must match the **whole** value, and a missing label is `""`. A string that
is no matcher raises `ValueError`.

**`muted_by(labels, firing, silences, inhibitions, now)`** says why an alert is muted, or `None`. Silences come first:

- `"silence 3"`: the silence with `id` 3 matches, and `starts <= now < ends`. Silences are dicts with `id`, `matchers`, `starts` and
  `ends`.
- `"inhibited by DatabaseDown"`: an inhibition is `{"source": [matchers], "target": [matchers], "equal": [label names]}`. The alert
  matches `target`, and in `firing` (the labels of all alerts that fire) there is one that matches `source` and has the same values for
  all `equal` labels. A source that also matches `target` does not count: otherwise two alerts could mute each other, and nobody would
  hear of either.

`Notifier` gets two optional keyword arguments, `inhibitions` and `max_silence` (seconds, 86400 by default), and a method:

**`silence(matchers, starts, ends, by, reason)`** returns the new silence's id: 1, 2, 3... It raises `ValueError` if `by` or `reason` is
blank, if it ends before or when it starts, if it lasts longer than `max_silence`, or if its matchers would match an alert **without any
labels**, since such a silence would mute nearly everything.

At each look at a group (stage 2), muted alerts count like this:

- They do not appear under `firing`, and cause neither a message nor a repetition.
- They are **not resolved** either: they stay in the group, and if they are still firing at a look after the silence ended, they are
  mentioned then, unless a message had already mentioned them before.
- All firing alerts of **all groups** can be the source of an inhibition, also those that are muted themselves.
- If people were told that an alert fires, they are told when it is resolved, even if it is muted by then.
