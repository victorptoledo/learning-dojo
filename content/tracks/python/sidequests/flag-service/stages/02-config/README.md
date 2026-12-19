Read flags from TOML. In `flagship/config.py`, `ConfigError` is given; write
`load_flags(text) -> dict[str, Flag]`, keeping the flags in file order. Parse with `tomllib`;
a syntax error is a `ConfigError` with one problem starting `toml: `.

A file holds only a `[flags]` table (empty is fine). Each flag:

| Field | Rule |
| --- | --- |
| key | `[a-z0-9]` then up to 63 of `[a-z0-9-]` |
| `variants` | a table with at least one variant; values of any TOML type |
| `enabled` | `true` or `false`; `true` when missing |
| `default` | a variant name |
| `off_variant` | optional, a variant name |
| `rules` | optional array of tables: `attribute` (non-empty string), `op` (`equals`, `in`, `starts_with` or `at_least`), `value`, `variant` (a variant name) |
| `rollout` | optional table of variant name to whole number 0 to 100, adding up to 100 |

The `value` must suit the op: `equals` a string, integer or boolean; `in` a non-empty array
of those (stored as a tuple); `starts_with` a string; `at_least` an integer (not a boolean).
Any other field is unknown.

**Report every problem, not the first.** A user fixing a file wants one list. Each problem is
`"<path>: <what is wrong>"`, the path dotted like `flags.f3.rules[1].value`, and for a bad
variant the message is `unknown variant 'maybe'`. Order: other top-level tables, then each
flag in file order; within a flag, unknown fields, `variants`, `enabled`, `default`,
`off_variant`, each rule (unknown fields, `attribute`, `op` or `value`, `variant`), then the
rollout (each entry, then the total, checked only when every entry is fine). A flag whose key
is bad, or that is not a table, gives that one problem. `ConfigError(problems)` carries them
all; `load_flags` returns only when there are none.
