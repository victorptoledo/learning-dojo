Write `checksum`, `parse_ipv4` and `build_ipv4`. All numbers are big-endian (network order).

**`checksum(data) -> int`**, the internet checksum (RFC 1071): add the data as 16-bit words
(pad an odd length with one zero byte), fold every carry above 16 bits back into the low 16
bits, and return the one's complement of the result. A header with its checksum in place sums
to `0`.

**The IPv4 header** (20 bytes, then options while the header length says so):

| Bytes | Field |
|---|---|
| 0 | version (high 4 bits, must be 4) and header length in 32-bit words (low 4 bits) |
| 1 | type of service (write 0) |
| 2–3 | total length: header plus payload |
| 4–5 | identification |
| 6–7 | flags and fragment offset (write 0) |
| 8 | TTL |
| 9 | protocol (1 ICMP, 6 TCP, 17 UDP) |
| 10–11 | header checksum, computed with these two bytes at 0 |
| 12–15, 16–19 | source and destination addresses |

**`build_ipv4(IPv4) -> bytes`**: a 20-byte header without options, then the payload.

**`parse_ipv4(packet) -> IPv4`**: addresses as dotted strings, the payload is the bytes after
the header up to the total length (a frame may carry padding after it). Checks, in order, with
the `ValueError` text:

| Problem | Text |
|---|---|
| fewer than 20 bytes | `too short` |
| version is not 4 | `not IPv4` |
| header length below 20 bytes or beyond the packet | `bad header length` |
| total length below the header length or beyond the packet | `bad total length` |
| the checksum of the header (options included) is not 0 | `bad checksum` |

> [!TIP]
> `struct.unpack("!H", ...)` reads one big-endian 16-bit number; `ipaddress.IPv4Address(four_bytes)`
> turns an address into text and `.packed` turns it back.
