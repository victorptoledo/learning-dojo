# Pieces in Any Order

Practice for *Congestion Window*. That was the sender. Now be the **receiver**. The network loses pieces, sends them twice and mixes them up, and the program that reads sees one clean stream of bytes. Write the class `Receiver(size)` in `receiver.py`. `size` is the place in its buffer, in bytes. The first byte of the stream has the number 0.

**`segment(seq, data) -> Ack`** takes a piece whose first byte has the number `seq`, and returns the answer to the sender, `Ack(ack, window, blocks)`:

- `ack` is the number of the next byte that is missing. After the bytes 0 to 99 it is 100, whatever came later.
- `window` is how much the sender may send from `ack` on: `size` minus the bytes that are ready but not yet read.
- `blocks` are the pieces behind a gap, as pairs `(first, end)`, where `end` is the byte **after** the last one. Pieces that touch or overlap are one block. This is a *selective acknowledgement*: the sender knows what it need not send again. The block that has changed with **this** segment comes first, then the others by their number, and at most **3** in total.

Rules:

- A piece can overlap with bytes that are there already. The bytes that came **first** stay.
- Bytes from `ack + window` on (as they were before the segment) are cut off: there is no place for them. Bytes before `ack` are ignored.
- A segment without data is a question. The answer is the same as the last one would be now, with all blocks by their number.

**`read(n) -> bytes`** gives the program at most `n` bytes that are ready, and makes place.

**`ready`** is the number of bytes that can be read now.

With the window, a slow program slows the sender down. Its answers say `window 0`, and that is no mistake of the network at all.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
