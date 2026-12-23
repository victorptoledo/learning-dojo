# DNS Message

`dig` is a program that builds a few bytes, sends them in one UDP datagram and decodes the
answer. Write both halves in `dnsmsg.py` with `struct` (RFC 1035). `Record` and `Response` are
given, and `tests/dnsgen.py` shows how the test messages are built.

## 1. `encode_name(name) -> bytes`

A name is a list of labels, each with its length in front, ending in a zero byte:
`www.example.com` is `3www7example3com0`. A final dot changes nothing, and the root (`""` or
`"."`) is a single zero byte. An empty label, a label over 63 bytes or an encoded name over 255
bytes is a `ValueError`. Names here are ASCII; anything else is a `ValueError`.

## 2. `build_query(id, name, rtype, recursion=True) -> bytes`

A 12-byte header of six 16-bit big-endian numbers: the id, the flags, and the number of
questions, answers, authority and additional records. For a query there is 1 question and the
flags are 0, plus `0x0100` (recursion desired) when `recursion`. Then the question: the name, the
type and the class (1, internet). An unknown type is a `ValueError` (the known ones are in
`TYPES`).

## 3. `decode_name(message, offset) -> tuple[str, int]`

The name at that offset, in lower case and without a final dot (`"."` for the root), and the
offset just **after** it. Names are compressed: a byte whose two top bits are 1 starts a 2-byte
**pointer**, whose other 14 bits are the offset where the name continues. After a pointer the
name ends, so the next offset is after its 2 bytes.

A hostile message can point a name at itself. A pointer must go strictly **backwards** (to a
lower offset than where the pointer itself is), a length byte starting with bits `01` or `10` is
invalid, and nothing may run past the end: all of these are a `ValueError`.

## 4. `parse_response(message) -> Response`

- `id`; `rcode` as a name from `RCODES`, or `RCODE<n>` for others (the low 4 bits of the flags);
  `authoritative` (`0x0400`); `truncated` (`0x0200`).
- `answers` and `authority`: lists of `Record(name, type, ttl, value)`. Ignore the additional
  section.
- `value` by type: `A` and `AAAA` the address as text; `CNAME` and `NS` the name; `MX`
  `"10 mail.example.com"`; `TXT` its strings joined with nothing between them. For any other type,
  `type` is `TYPE<n>` (or its name in `TYPES`) and `value` is the data in hexadecimal.
- A message without the response bit (`0x8000`), or one that is cut short, is a `ValueError`.

Each record is a name, then type, class, TTL (32 bits) and data length, then the data. The names
inside the data may be compressed too, so decode them from the whole message.

There are 2 tests in `tests/test_visible.py` and more hidden ones.
