Decide a flag for one user. `flagship/rules.py` gives the frozen dataclasses `Rule`, `Flag`
and `Decision`; write `Rule.matches`, `bucket` and `evaluate`.

`evaluate(flag, context)` returns a `Decision(key, variant, value, reason)`, where `value` is
`flag.variants[variant]`. The context maps attribute names to `str`, `int` or `bool`. In order:

1. A flag with `enabled=False` gives its `off_variant` (or its `default` when it has none),
   reason `"disabled"`.
2. Otherwise the **first** rule that matches gives its variant, reason `"rule N"` (N counts
   from 1).
3. Otherwise, when the flag has a rollout and the context has a non-empty string `"user"`,
   the rollout decides, reason `"rollout"`.
4. Otherwise the default, reason `"default"`.

A rule matches when the context has its attribute and:

| op | matches when the attribute |
| --- | --- |
| `equals` | is equal to `value` **and of the same type** (`True` is not `1`, `"70"` is not `70`) |
| `in` | is equal to one of the items of the tuple `value`, same type |
| `starts_with` | is a string that starts with the string `value` |
| `at_least` | is an `int` (not a `bool`) and is `>=` the `int` `value` |

**Rollouts** must give a user the same variant on every call, on every machine, and must not
give the same users the first 10% of every flag. `bucket(key, user)` is the first 8 bytes of
`sha256(f"{key}/{user}")`, as a big-endian unsigned integer, modulo 10,000. The rollout is a
tuple of `(variant, percent)`; with `rollout=(("on", 25), ("off", 75))`, buckets 0 to 2499
are `on` and 2500 to 9999 are `off`.

`hash()` would not do: it changes between runs of Python. `match` on the op keeps the rules
readable; `type(a) is type(b)` tells `True` from `1`.
