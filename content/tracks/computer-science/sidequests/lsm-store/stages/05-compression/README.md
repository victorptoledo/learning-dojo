Compress each block, and measure what the design costs.

| Name | Does |
| --- | --- |
| `lz77_compress(data, window=255, min_match=3)` | a list of tokens: a literal run `00 varint(n) <n bytes>`, or a back-reference `01 varint(offset) varint(length)` meaning "copy `length` bytes starting `offset` back" |
| `lz77_decompress(data)` | the original bytes; an unknown tag or an offset of 0 or beyond what was produced is a `ValueError` |
| `write_amplification(tree)` | bytes written to tables (flushes and compactions) / bytes of keys and values given to `put` and `delete`, 2 decimals; 0.0 before any write |
| `read_amplification(tree)` | `table_reads / gets`, 2 decimals; 0.0 before any `get` |

**Compressing:** at each position, find the longest match starting 1 to `window` bytes back
(the smallest offset among equally long ones); a match may run into the bytes it is copying
(`aaaaaaaa` is one `a` and a copy of 7 at offset 1). At least `min_match` bytes: emit pending
literals, then the reference. Otherwise add the byte to the pending literals.

`build_table` stores each block compressed (the index offsets and lengths are those of the
stored bytes) and `Table` decompresses a block when it reads it. `LSM` counts `.user_bytes`,
`.table_bytes` and `.gets`.
