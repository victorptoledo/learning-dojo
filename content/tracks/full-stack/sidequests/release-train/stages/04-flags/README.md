Add feature flags, so code can ship dark and reach users a slice at a time.

`fnv1a(text)`: the 32-bit FNV-1a hash (offset basis `0x811c9dc5`, prime `0x01000193`, one
step per UTF-16 code unit, kept unsigned).

**`evaluate(flag, user)`** (the user has an `id` and other string attributes):

1. a disabled flag is the **kill switch**: `flag.off`;
2. the first rule whose attribute value is in its list gives its variant;
3. otherwise the user's bucket is `fnv1a("<key>:<id>") % 100`; walk the rollout's variants in
   order adding up their percentages, and the first whose running total is above the bucket
   wins;
4. otherwise `flag.off`.

Hashing the key with the id keeps a user in the same bucket on every server and every visit,
but in different buckets for different flags.

**`validateFlag(flag)`**: `new-checkout: rollout adds up to 110%` above 100, and
`new-checkout: percentages are whole and positive` for a negative or fractional one.

**`staleFlags(flags, today, days)`**, by key, for flags not updated in the last `days` days
(updated on or before `today − days`): a disabled one is `a-dead: off since 2026-01-01, remove
the flag and its code`; an enabled one with no rules and a variant at 100% is `z-done: on for
everyone since 2026-01-10, make it the code`.
