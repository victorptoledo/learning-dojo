# Back References

Practice for *Huffman Codec*. Huffman gives short codes to frequent letters. The other half of every zip file is **LZ77**: when some text was already there, write "go back 6, copy 5" instead. Write `lz.py`.

A compressed text is a list of tokens: an `int` is one byte as it is, and a pair `(distance, length)` means "go `distance` bytes back in the output and copy `length` bytes from there".

- **`decompress(tokens)`** returns the `bytes`. A copy can be **longer than its distance**: `[97, (1, 4)]` is `aaaaa`, because the copy reads what it has just written. A distance below 1, a distance that goes before the start, or a length below 1 raises `ValueError`.
- **`compress(data, window=4096)`** makes the tokens, from left to right. At each place it takes the **longest** match that starts at most `window` bytes back. With the same length it takes the **nearest** one. A match has 3 to 255 bytes; without one, the byte goes out as it is. A match may run into itself, as above.
- **`size(tokens)`** says how many bytes the tokens need in a file: 1 for a byte and 3 for a pair, plus one *flag* byte for every 8 tokens (or a part of 8) to tell them apart.

`compress(b"banana")` is `[98, 97, 110, (2, 3)]`. Text from people gets smaller. Random bytes get larger: no compressor can win everywhere.

A simple search that looks at every place in the window is fast enough here.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
