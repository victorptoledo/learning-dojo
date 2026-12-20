Quality changes without a deploy when anything that shapes the output changes: the model behind
an alias, a prompt edit, a new index. Keep all of it in one bundle, pinned, and give every
version a fingerprint that traces can carry.

A bundle: `{"model": ..., "prompt": ..., "temperature": ..., "retrieval": {"top_k": ..., "index": ...}}`.

**`check_bundle(bundle)`** returns its problems, in this order:

| Key | Rule | Problem |
| --- | --- | --- |
| `model` | pinned: matches `PINNED_MODEL` (ends in `-YYYYMMDD` or `-v1.2`) and does not end in an alias from `ALIASES` | `model: 'acme-8b-latest' is not a pinned version` |
| `prompt` | `name@x.y.z` | `prompt: 'support' is not name@x.y.z` |
| `temperature` | a number (not a boolean) from 0 to 2 | `temperature: 3 is not between 0 and 2` |
| `retrieval` | present | `retrieval: missing` |
| `retrieval.top_k` | a whole number from 1 to 50 | `retrieval.top_k: 0 is not between 1 and 50` |
| `retrieval.index` | a snapshot, `name@YYYY-MM-DD` | `retrieval.index: 'kb' is not name@YYYY-MM-DD` |

Values in messages are shown with `repr`.

**`fingerprint(bundle)`** is the first 12 hex digits of the SHA-256 of the bundle as canonical
JSON: sorted keys, separators `,` and `:`, `ensure_ascii=False`. Key order does not change it.

**`diff(old, new)`** lists every changed path, with nested keys joined by dots, sorted:
`retrieval.top_k: 5 -> 8`, and `(missing)` for a side without it.

**`ConfigStore`**:

- `publish(bundle, actor)` refuses a bundle with problems, raising a `ValueError` with the problems
  joined by `; `. Otherwise it keeps a deep copy by fingerprint and returns the fingerprint.
  Publishing the live bundle again adds nothing to `history`, a list of `(fingerprint, actor)`.
- `live()` returns the latest fingerprint.
- `what_changed(before, after)` returns the diff between two fingerprints it knows. An unknown
  fingerprint is a `KeyError`.

> [!TIP]
> When a quality proxy drops on Thursday, the first question is "what changed?". With the
> fingerprint on every trace, the answer is one `what_changed` away.
