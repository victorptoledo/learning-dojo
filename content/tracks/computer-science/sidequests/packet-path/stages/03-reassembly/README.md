Add `Reassembler(initial_seq)`: the receiving side of one TCP connection. `initial_seq` is the
sequence number of the first byte of data.

| Member | Does |
|---|---|
| `receive(seq, data) -> bytes` | takes a segment whose first byte has sequence number `seq` and returns the bytes that are now ready **in order** (often `b""`) |
| `ack` | the sequence number of the next byte expected, what an ACK would carry |
| `buffered` | how many bytes are held, received but not deliverable yet |

Rules:

- Sequence numbers are 32 bits and **wrap**: after `2**32 - 1` comes `0`. Compare them modulo
  `2**32`: a segment starting less than `2**31` after `ack` is ahead of it; anything else
  starts before it.
- A byte already delivered is never delivered again: a segment that starts before `ack` gives
  only its new part, if any.
- When held segments overlap, the byte received first is kept.
- The receive window is 65,535 bytes: bytes at `ack + 65535` or later are dropped, not held.

> [!TIP]
> Hold bytes by their offset from `ack`. Each delivery moves `ack` and shifts what is left.
