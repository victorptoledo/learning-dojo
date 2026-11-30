# Sidequest: Packet path

The networking lesson draws the layers as boxes. This sidequest makes them bytes: you follow a
packet from the header a host writes, through a router and a home NAT, to the TCP stream an
application reads. You write `net.py`, in four stages:

1. **Headers:** the internet checksum, and IPv4 headers parsed, checked and built.
2. **Routing:** a table that picks the longest matching prefix, and forwarding that lowers the
   TTL and fixes the checksum.
3. **Reassembly:** a TCP byte stream rebuilt from segments that arrive out of order, twice, or
   overlapping, with 32-bit sequence numbers that wrap.
4. **NAT:** private endpoints mapped to public ports, inbound packets filtered to the peers a
   flow talked to, and idle flows forgotten.

How it is checked:

- The tests build packets byte by byte and compare fields, bytes and checksums; broken packets
  are a `ValueError` whose message the tests compare.
- Time in the NAT is a function `clock() -> float` (seconds), which the tests move by hand.
- Standard library only (`struct` and `ipaddress` help). `tests/` is yours too.

When you are done, `[A]` copies a review prompt: ask an AI what changes for IPv6 at each stage,
and why IPv6 networks rarely need a NAT.
