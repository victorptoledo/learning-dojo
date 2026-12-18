Write the table format. An **entry** is `(key, seq, value)`: bytes, a sequence number (higher is
newer), and bytes, or `None` for a deletion (a **tombstone**).

| Name | Does |
| --- | --- |
| `encode_varint(n)` | unsigned LEB128: 7 bits a byte, lowest first, the high bit set on every byte but the last (`300` is `ac 02`); negative is a `ValueError` |
| `decode_varint(data, pos)` | `(value, position after it)`; running out of bytes is a `ValueError` |
| `build_table(entries, block_size=64)` | the bytes of a table |
| `Table(data)` | reads the footer and the index; `.blocks`, `.reads`, `.versions(key)`, `.get(key)`, `.scan()` |

**Layout of `build_table`**, entries sorted by key, then newest (highest `seq`) first:

1. **Data blocks.** Each record is `varint(len key) key varint(seq) kind varint(len value) value`,
   with `kind` 1 for a value and 0 for a tombstone (whose value is empty). A block is closed as
   soon as it reaches `block_size` bytes, and after the last record.
2. **Index:** `varint(number of blocks)`, then for each block `varint(len first key) first_key
   varint(offset) varint(length)`.
3. **Footer:** the index's offset as 8 bytes big-endian, then `MAGIC` (`b"LSM1"`).

**Reading.** `Table(data)` fails with `ValueError` when the data is shorter than a footer or
does not end with `MAGIC`. `.reads` counts the blocks decoded. `.versions(key)` returns every
`(seq, value)` of the key, newest first, decoding only the blocks that can hold it: binary
search the index for the blocks whose first key is below the key, start at the last of them
(or the first block), and go on while blocks start at or below the key (versions can spill
over several blocks). `.get(key)` is the newest version or `None`; `.scan()` decodes every
block and returns all entries in order.
