Write `answer(zones, data, udp=True) -> bytes | None`: from the bytes of a query to those of the response. The kata *DNS Message* reads responses;
here you write them.

**Reading.** The header is six 16-bit numbers: id, flags, and the counts of questions, answers, authority and additional records.

- Fewer than 12 bytes, or the response flag (`0x8000`): `None`. Two servers that answer each other's answers never stop.
- Opcode (bits `0x7800`) not 0: `NOTIMP`. Not exactly one question, or a message that you cannot read: `FORMERR`. These two answers are only a header, with counts of 0.
- A query has no reason to use compression: a label length over 63 is `FORMERR`, and so are bytes that are not ASCII and dots inside a label.
- After the question there may be records. Read them all (`FORMERR` if cut short) and look for **EDNS**: a record of type 41 with an empty name, whose *class* is the largest UDP response that the client accepts. Two of them, or one with a name, is `FORMERR`.

**Answering.** Types 251 to 255 (zone transfers, `ANY`) are `NOTIMP`; a class that is not 1, or a name in none of the zones, is `REFUSED`. Otherwise use `lookup` in the zone with the longest origin that contains the name. A type that you do not know is
simply not there: NODATA or `NXDOMAIN`.

**Writing.**

- Flags: `0x8000`, `0x0400` if authoritative, `0x0100` (recursion desired) copied from the query, the opcode copied, and the rcode: `NOERROR` 0, `FORMERR` 1, `SERVFAIL` 2, `NXDOMAIN` 3, `NOTIMP` 4, `REFUSED` 5.
- The question is copied byte by byte, with its upper and lower case: some resolvers mix them on purpose, to make false answers harder.
- A record is its name, type, class 1, TTL (32 bits), length of the data (16 bits) and data. Names, also inside `NS`, `CNAME`, `MX` and `SOA`, are **compressed**: if the name or an ending of it was already written, in the question too, put a pointer there (`0xC000` plus the offset, when the offset is below `0x4000`). In `TXT`, each string has at most 255 bytes, after a byte with
  its length; a longer text takes several.
- If the query had EDNS, the response ends with your own: an empty name, type 41, class 1232, TTL 0 and no data, counted as an additional record.

**Fitting.** Over TCP the limit is 65535 bytes. Over UDP it is 512, or with EDNS what the client says, but never under 512 nor over 1232, which avoids fragments. If answers and authority do not fit, send none of the three sections, only the EDNS record, and
set the flag `0x0200` (*truncated*): the client will come back over TCP. If only the additional records do not fit, write those that do, stopping at the first that does not, without the flag.
