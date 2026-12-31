# Mixed-Up Bytes

Practice for *Bit Decoder*. A sensor writes small files, and somebody read them with the wrong **byte order**: a temperature of 21 degrees became 5376. Write `mixed.py` with nothing but arithmetic and bit operations: no `struct`, no `int.from_bytes`, no `int.to_bytes`.

- `read_uint(data, order)` turns bytes into a number without a sign. `order` is `"big"` (the most significant byte comes first) or `"little"` (it comes last). No bytes at all are `0`. Another order raises `ValueError`.
- `write_uint(number, size, order)` is the way back: exactly `size` bytes. A number that is negative or does not fit raises `OverflowError`.
- `swap(number, size)` returns the number that you see when somebody reads the bytes in the wrong order.
- `dump(data)` shows bytes as people look at them, 8 in each line: the position in hex with four digits, the bytes in hex, and the text. A byte outside `0x20` to `0x7e` is a `.` in the text. The hex part always has the width of 8 bytes. No bytes: an empty string.

```text
0000  53 45 4e 53 00 15 0a ff  SENS....
0008  6f 6b                    ok
```

`parse(data)` reads a file of the sensor and returns a dict with `values` and `order`. It starts with the four letters `SENS`. The next two bytes are the **mark** `0x0102` in the byte order of the sensor: from them you know the order of everything that follows. Then comes a 2-byte count, and then that many 2-byte
values. Wrong letters, a wrong mark, and too few or too many bytes raise `ValueError`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
