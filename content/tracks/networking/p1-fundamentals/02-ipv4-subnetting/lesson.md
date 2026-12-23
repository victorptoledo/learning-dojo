# IPv4 Addresses and Subnets

An address answers two questions at once: *which network* and *which host in it*. Where the line
between the two falls is the most useful piece of arithmetic in networking.

## The prefix draws the line

`10.0.5.77/26` is 32 bits, and `/26` says that the first 26 are the network:

```text
10.0.5.77        00001010.00000000.00000101.01|001101
mask /26         11111111.11111111.11111111.11|000000   = 255.255.255.192
network          00001010.00000000.00000101.01|000000   = 10.0.5.64
broadcast        00001010.00000000.00000101.01|111111   = 10.0.5.127
```

- **Network address**: all host bits 0. It names the subnet.
- **Broadcast address**: all host bits 1. It reaches everyone in it.
- **Usable hosts**: what is between them, `2^(32 - prefix) - 2`; here 62.

Two exceptions: a **/31** joins two routers and uses both of its addresses, and a **/32** is one host,
used in routes and firewall rules.

## In your head

The size of the subnet is a power of two, and **every subnet starts on a multiple of its size**. For
`10.0.5.77/26`: a /26 has 64 addresses, the multiples are 0, 64, 128, 192, and 77 falls in the block that
starts at 64 and ends just before 128. Done.

| Prefix | Addresses | Usable | Mask |
| --- | --- | --- | --- |
| /24 | 256 | 254 | 255.255.255.0 |
| /25 | 128 | 126 | 255.255.255.128 |
| /26 | 64 | 62 | 255.255.255.192 |
| /27 | 32 | 30 | 255.255.255.224 |
| /28 | 16 | 14 | 255.255.255.240 |
| /29 | 8 | 6 | 255.255.255.248 |
| /30 | 4 | 2 | 255.255.255.252 |
| /23, /22, /20, /16 | 512, 1024, 4096, 65,536 | minus 2 | |

One step in the prefix doubles or halves the size.

## Addresses with a meaning

| Range | Use |
| --- | --- |
| `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16` | **private** (RFC 1918): anyone may use them inside, nobody routes them on the internet |
| `100.64.0.0/10` | shared space for the NAT of internet providers (CGNAT) |
| `127.0.0.0/8` | this machine |
| `169.254.0.0/16` | link-local: what a host gives itself when DHCP does not answer. Clouds use `169.254.169.254` for metadata |
| `224.0.0.0/4` | multicast |
| `192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24` | documentation, such as the examples here |

Old texts talk about "class A, B and C" networks. Classes ended in 1993 with **CIDR**: the prefix is
always explicit.

## What the mask does in practice

A host uses its own mask for one decision: *is the destination my neighbour?* If yes, it asks for
its MAC with ARP; if not, it sends the packet to the gateway. So a wrong mask gives strange, partial
failures:

- mask **too wide** (`/16` instead of `/24`): it believes that remote hosts are neighbours, asks with ARP
  and nobody answers. Some places are unreachable, the internet works;
- mask **too narrow**: it sends its neighbours' traffic to the router, which usually works, a little slower;
- wrong **gateway**: the local network works, nothing else does.

## Planning

Give each group of devices a subnet of the right size: **VLSM** means that they need not all be equal.
Allocate the largest first and nothing is wasted. A good plan also follows these rules:

- **Leave room.** Changing a subnet later means renumbering machines. Cloud providers also reserve
  addresses in each subnet (AWS keeps 5), and Kubernetes may use one address per pod.
- **Make it summarisable.** If all of production is inside `10.40.0.0/18`, one route and one firewall
  rule describe it. Random blocks need dozens.
- **Never overlap.** Two networks that both use `10.0.0.0/16` cannot be connected by VPN or peering
  without NAT. Before choosing, list the offices, clouds, partners and VPNs, and avoid
  `192.168.0.0/24` and `192.168.1.0/24`, which are in half of the world's homes.
- **Write it down** in one place, an *IPAM* (IP address management) tool or at least a file in Git.

## DHCP: getting an address

A new host has no address, so it shouts (UDP broadcast, ports 67 and 68), in four steps called **DORA**:

```text
client  -> everyone   Discover   "is there a DHCP server?"
server  -> client     Offer      "you could be 10.0.10.57"
client  -> everyone   Request    "I take 10.0.10.57 from that server"
server  -> client     Ack        "yours for 8 hours; mask, gateway and DNS are these"
```

The address is a **lease**. At half of its time the client renews it. Broadcasts stop at the router, so
one DHCP server for many VLANs needs a **relay** on each router. Servers and printers get a
*reservation*: always the same address for the same MAC. A `169.254.x.x` address on a PC means that
nobody answered the Discover.

## Summary

- The prefix splits network and host; a subnet has `2^(32 - prefix)` addresses and starts on a multiple of its size.
- The mask decides between "ask my neighbour" and "give it to the gateway".
- Plan with room to grow, blocks that summarise, and no overlaps with any network you may connect to one day.
- DHCP leases an address, mask, gateway and DNS server; relays carry it across routers.

## Further reading

- RFC 4632, "Classless Inter-domain Routing (CIDR)": <https://www.rfc-editor.org/rfc/rfc4632>
- RFC 1918, "Address Allocation for Private Internets": <https://www.rfc-editor.org/rfc/rfc1918>
- RFC 2131, "Dynamic Host Configuration Protocol": <https://www.rfc-editor.org/rfc/rfc2131>
- Practical Networking, "Subnetting Mastery": <https://www.practicalnetworking.net/stand-alone/subnetting-mastery/>
- Python `ipaddress` module, used in the next kata: <https://docs.python.org/3/library/ipaddress.html>
