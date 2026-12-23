# IPv6: Addresses Without Scarcity

IPv4 has 4.3 billion addresses for more people than that, each with several devices. NAT hid the
problem for decades. IPv6 removes it: 128 bits, enough to give every network more addresses than the
whole IPv4 internet. It is not the future: in April 2026 Google saw half of its users arrive over
IPv6 for the first time, and mobile networks are often IPv6 inside.

## Reading an address

Eight groups of four hexadecimal digits, and two rules to shorten them:

```text
2001:0db8:0000:0000:0000:0000:0000:0042
2001:db8:0:0:0:0:0:42                     1. drop leading zeros in each group
2001:db8::42                              2. replace ONE run of zero groups by ::
```

The recommended text (RFC 5952) is lower case, with `::` for the longest run. Because the same address
can be written in many ways, **compare parsed addresses, never strings**. In a URL it needs
brackets, so that the port is clear: `https://[2001:db8::42]:8443/`.

## The addresses of one host

An interface normally has several addresses at once:

| Range | Name | Scope |
| --- | --- | --- |
| `2000::/3` | global unicast | the internet |
| `fe80::/10` | **link-local** | this link only; every interface has one |
| `fd00::/8` (part of `fc00::/7`) | unique local (ULA) | inside an organisation, the closest thing to RFC 1918 |
| `ff00::/8` | multicast | a group, such as `ff02::1`, all nodes of the link |
| `::1` | loopback | this machine |
| `2001:db8::/32` | documentation | examples |

A link-local address is ambiguous on a machine with two interfaces, so you say which one:
`ping fe80::1%eth0`. There is **no broadcast** in IPv6: multicast does that work.

## Neighbours and routers

ARP is replaced by **neighbour discovery** (NDP), carried in ICMPv6:

- *Neighbour Solicitation* and *Advertisement*: "who has this address?", sent to a small multicast
  group instead of to everyone;
- *Router Advertisement* (RA): each router announces the prefix of the link and itself as the default gateway.

With an RA a host can configure itself, with no server. This is **SLAAC**: it takes the 64-bit prefix
from the RA and adds 64 bits of its own. Those used to come from the MAC address; now they are random and
stable per network, plus temporary ones that change for privacy. **DHCPv6** exists too, for those who need
central control, but the gateway always comes from the RA, and Android does not use DHCPv6 for addresses.

> [!WARNING]
> Never block all of ICMPv6. Without it there is no neighbour discovery, no gateway and no path MTU
> discovery: IPv6 routers do not fragment, they answer *Packet Too Big* and the sender adapts.

## Planning is easier

| Prefix | For |
| --- | --- |
| /32 or shorter | an internet provider |
| /48 | a site: 65,536 subnets |
| /56 | a home or small site: 256 subnets |
| **/64** | **every LAN**, with ten hosts or ten thousand |
| /127 | a link between two routers |

You stop counting hosts and start counting *subnets*. Give meaning to the 16 bits between /48 and /64: for
example, `2001:db8:40:PZSS::/64` with a digit for the environment, one for the zone and two for the subnet.

There is normally no NAT. Every host has a global address, but that does **not** mean that it is open to
everyone: a stateful firewall gives the same protection that people attribute to NAT.

## Living with both

- **Dual stack**: hosts have both. DNS returns `A` and `AAAA`, and clients race the two connections, with a small
  head start for IPv6 (*Happy Eyeballs*, RFC 8305), so a broken IPv6 path costs a fraction of a second instead of a timeout.
- **IPv6-only with NAT64 and DNS64**: mobile networks and some clouds do this. DNS invents an `AAAA`
  (`64:ff9b::203.0.113.9`) for sites with only IPv4, and a gateway translates.

What breaks is usually in the details:

- a **firewall with rules only for IPv4**, while IPv6 is open (or closed) without anyone noticing;
- a `VARCHAR(15)` column, or a regular expression, for "the IP address" (the longest text needs 45 characters);
- a rate limit per address: one home has 2⁶⁴ of them, so limit **per /64**;
- a program that listens only on `0.0.0.0`; on most systems `::` accepts both.

## Summary

- 128 bits in hexadecimal; drop leading zeros, one `::`; compare parsed values.
- Every interface has a link-local address, and usually several global ones.
- NDP over ICMPv6 replaces ARP; router advertisements give the prefix and the gateway; SLAAC does the rest.
- A site gets a /48 or /56, a LAN is always a /64.
- With dual stack, everything you do for IPv4 (rules, monitoring, tests) must be done twice.

## Further reading

- RFC 8200, "Internet Protocol, Version 6": <https://www.rfc-editor.org/rfc/rfc8200>
- RFC 4861, "Neighbor Discovery for IPv6": <https://www.rfc-editor.org/rfc/rfc4861>
- RFC 5952, "A Recommendation for IPv6 Address Text Representation": <https://www.rfc-editor.org/rfc/rfc5952>
- RFC 8305, "Happy Eyeballs Version 2": <https://www.rfc-editor.org/rfc/rfc8305>
- APNIC Blog, "Google hits 50% IPv6" (2026): <https://blog.apnic.net/2026/04/28/google-hits-50-ipv6>
