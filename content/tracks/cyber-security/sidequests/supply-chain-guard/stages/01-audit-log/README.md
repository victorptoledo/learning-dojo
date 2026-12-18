Write a tamper-evident audit log.

| Name | Does |
| --- | --- |
| `GENESIS` | 64 zeros: the `prev` of the first entry |
| `canonical(record)` | the record as compact JSON bytes with sorted keys, UTF-8 kept as is (`ensure_ascii=False`): the same record always gives the same bytes |
| `link(prev, record)` | `sha256(prev as bytes + canonical(record))` in hex |
| `AuditLog(key)` | `.entries`; `.append(record)` adds and returns `{"index", "prev", "hash", "record"}`; `.checkpoint()` returns `{"index", "hash", "mac"}` for the last entry (`ValueError` when empty) |
| `mac(key, index, digest)` | HMAC-SHA256 with the key over `"<index>:<digest>"`, in hex |
| `verify(entries, checkpoint=None, key=None)` | `(True, None, None)` or `(False, index, reason)` for the first problem |

`verify` walks the entries in order and reports the first entry whose `index` is not its
position (`"index"`), whose `prev` is not the previous entry's `hash` (or `GENESIS`)
(`"prev"`), or whose `hash` is not `link(prev, record)` (`"hash"`). With a checkpoint: a MAC that
does not match (compare with `hmac.compare_digest`) is `"checkpoint"` at the checkpoint's index;
a checkpoint beyond the entries is `"truncated"` at `len(entries)`; an entry at that index with
another hash is `"checkpoint"`.

> [!NOTE]
> A hash chain alone proves nothing to someone who can rewrite the whole log: they recompute
> every hash. The checkpoint, kept somewhere the attacker cannot write and signed with a key
> they do not have, is what pins the history down.
