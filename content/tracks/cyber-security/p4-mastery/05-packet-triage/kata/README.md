# Packet Triage

An analyst's first pass over a capture: decode the packets, check them against the firewall
policy, and flag reconnaissance with the matching MITRE ATT&CK technique. Everything is in
`netsec.py`, standard library only (`struct` and `ipaddress` are all you need). `Packet` and
`Finding` are given. `tests/pcapgen.py` shows how the test captures are built.

## 1. `parse_pcap(data: bytes) -> list[Packet]`

The classic **pcap** format (what `tcpdump -w` writes):

- A 24-byte global header. Its magic number tells the byte order: the bytes `d4 c3 b2 a1` mean
  little-endian, `a1 b2 c3 d4` big-endian; anything else is a `ValueError`. The last 4 bytes are
  the link type, which must be 1 (Ethernet).
- Then records: a 16-byte header (seconds, microseconds, captured length, original length, in
  the file's byte order) followed by that many bytes of frame. `ts` is
  `seconds + microseconds / 1_000_000`. A record cut short is a `ValueError`.
- Frames: a 14-byte Ethernet header whose bytes 12 and 13 are the EtherType. Keep only IPv4
  (`0x0800`) and skip the rest (ARP, IPv6). In the IPv4 header (network byte order), the low 4
  bits of the first byte times 4 are the header length, byte 9 the protocol, bytes 12 to 19 the
  source and destination.
- TCP (6): ports in the first 4 bytes; the flags byte is byte 13 of the TCP header. Write
  `flags` as letters in this order: `S` (0x02), `A` (0x10), `F` (0x01), `R` (0x04), `P` (0x08),
  `U` (0x20). A SYN-ACK is `"SA"`.
- UDP (17): ports in the first 4 bytes. ICMP (1): `icmp_type` is the first byte (8 is an echo
  request, a ping). Other protocols: `proto` is the number as a string.

## 2. `Firewall(rules).decide(packet) -> "allow" | "deny"`

```text
allow tcp from 10.0.9.0/24 to any port 22     # comments and blank lines are ignored
deny  tcp from any to any port 22
allow tcp from any to 10.0.1.0/24 port 8000-8100
allow icmp from any to any
```

`ACTION PROTO from SRC to DST [port N | port N-M]`: the action is `allow` or `deny`; the
protocol `tcp`, `udp`, `icmp` or `any`; addresses are `any`, an address or a CIDR network;
ports only for `tcp` and `udp`, 0 to 65535, low ≤ high. Anything else is a `ValueError` from the
constructor. The **first** rule that matches decides; no match means `deny` (default deny).

## 3. `detect(packets, threshold=10) -> list[Finding]`

Only **TCP packets whose flags are exactly `S`** (connection attempts) and **ICMP echo
requests** count.

| `kind` | Rule | `technique` | `count` |
| --- | --- | --- | --- |
| `port-scan` | one source sends SYNs to at least `threshold` **distinct** ports of one destination | `T1046` Network Service Discovery | distinct ports |
| `ssh-brute-force` | one source sends at least 5 SYNs to port 22 of one destination | `T1110` Brute Force | SYNs |
| `ping-sweep` | one source sends echo requests to at least `threshold` distinct destinations (`dst` is `None`) | `T1018` Remote System Discovery | destinations |

Sort the findings by kind, then source, then destination.

There are 2 tests in `tests/test_visible.py` and 20 hidden ones.
