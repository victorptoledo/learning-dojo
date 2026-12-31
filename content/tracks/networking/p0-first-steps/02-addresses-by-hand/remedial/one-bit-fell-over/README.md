# One Bit Fell Over

Practice for *Addresses by Hand*. At the start of each IPv4 packet there are at least 20 bytes, the **header**. The numbers in it have fixed places:

| Byte | What |
| --- | --- |
| 0 | the version (left 4 bits, always 4) and the length of the header in units of **4 bytes** (right 4 bits, at least 5) |
| 2 and 3 | the length of the whole packet, header included |
| 8 | the *time to live*: each router takes one away, and at 0 the packet dies. So it cannot go in circles forever |
| 9 | what is inside: 1 is ICMP, 6 is TCP, 17 is UDP |
| 10 and 11 | the **checksum** |
| 12 to 15, 16 to 19 | the address of the sender, and of the receiver |

Numbers with two bytes have the larger part first. Write `header.py`:

- **`checksum(data) -> int`**: take the bytes as numbers of 16 bits (with an odd length, add a zero byte at the end) and add them up. When the sum is larger than 16 bits, cut off what is too much on the left and add it on the right, until it fits. Then turn over all 16 bits.
- **`read(packet) -> Header`**: `Header(length, total, ttl, protocol, source, target)`, with `length` in bytes and the addresses as text. `ValueError` for: fewer than 20 bytes, another version, a header length below 20 or longer than the data, a total smaller than the header or larger than the data, and a wrong checksum. A header is right when the checksum over **all** of its bytes, with the checksum itself in it, is 0.
- **`forward(packet) -> bytes | None`** does the work of a router: one less *time to live*, and a new checksum (it is calculated with zeros in the bytes 10 and 11). Everything else stays. When the time would be 0, the answer is `None`. A bad packet raises the `ValueError` of `read`.

No `ipaddress` here. `int.from_bytes` helps.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
