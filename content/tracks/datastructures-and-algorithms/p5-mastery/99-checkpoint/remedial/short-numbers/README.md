# Short Numbers

Practice for *Checkpoint 5*. A search engine stores long lists of page numbers. Most need only a few bits, but a `long` always takes 8 bytes. Write `ShortNumbers` with the **varint** format that Protocol Buffers use.

A number is cut into groups of **7 bits**, the lowest group first. Each group is one byte. The highest bit of the byte (`0x80`) is `1` when **more bytes follow** and `0` in the last one.

```text
5    →  00000101                      1 byte
300  →  10101100 00000010             300 = 0b10_0101100
```

| Method | What it does |
| --- | --- |
| `byte[] encode(long[] numbers)` | all numbers, one after the other |
| `long[] decode(byte[] bytes)` | the numbers again |
| `byte[] encodeSorted(long[] sorted)` | encodes the first number and then only the **differences**: `1000, 1003, 1010` becomes `1000, 3, 7` |
| `long[] decodeSorted(byte[] bytes)` | the sorted numbers again |

- Every `long` works, also negative ones. They need 10 bytes, because their highest bit is set. Shift with `>>>`: `>>` brings in ones from the left, and the loop never ends.
- A `byte` in Java has a sign. Use `b & 0x7F` for the 7 bits, and turn them into a `long` **before** you shift them to the left.
- `decode` throws `IllegalArgumentException` when the bytes end in the middle of a number, or when a number has more than 10 bytes.
- `encodeSorted` gets numbers that never go down.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
