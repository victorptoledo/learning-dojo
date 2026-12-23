# Integration Kata: The Office Network

Two floors, three VLANs, two routers and a ticket that says "the printer does not answer". Build
the pieces that carry a packet across the office, then the tool that says where it stops. All in
`office.py`; the `ipaddress` module is allowed. The dataclasses are given.

## 1. `Switch(ports).receive(port, frame) -> list[str]`

`ports` maps a port name to its VLAN (every port is an access port). `receive` returns the ports
the frame leaves by, sorted by name:

- It first **learns**: the source MAC is now behind this port, in this port's VLAN. A MAC that
  moved is relearned.
- A known destination **in the same VLAN** goes to that port only. If that is the port it came
  from, the frame goes nowhere (`[]`).
- An unknown destination, or the broadcast address `ff:ff:ff:ff:ff:ff`, is **flooded** to every
  other port of the VLAN.
- An unknown port is a `ValueError`.

## 2. `first_hop(host, dst) -> str | None`

The address whose MAC the host asks for with ARP: `dst` itself when it is in the host's subnet,
otherwise the host's `gateway` (which may be `None`).

## 3. `next_hop(router, dst) -> str | None`

`interfaces` are addresses with a prefix (`10.0.10.1/24`), each a directly connected network.
`routes` maps a prefix to the address of the next router. The **longest matching prefix** wins,
connected networks included; for a connected network the next hop is `dst` itself. `None` means
no route.

## 4. `trace(network, src, dst, ttl=30) -> Trace`

Follows a packet from the host **named** `src` to the address `dst`. `hops` holds the names of
the routers it reached, in order, and `outcome` is one of:

| `outcome` | When |
| --- | --- |
| `delivered` | it reached the host or the router that owns `dst` |
| `no route` | the host has no gateway for it, or a router has no route |
| `ttl exceeded` | a router lowered the TTL to 0 (it lowers it by 1 before forwarding) |
| `host unreachable` | nobody on the last network answers ARP for the next address |

A router that owns `dst` accepts the packet without touching the TTL.

An address answers ARP only on its own network: the host or router interface that holds it must
have the **sending** interface's address inside its subnet. (A router sends from the interface
whose network contains the next address.) That is how a host with a wrong mask gets caught: it
asks for its neighbour's neighbour and nobody answers.

## 5. `diagnose(network, a, b) -> str`

Both names are hosts. A conversation needs both directions, so trace `a` to `b`, then `b` to
`a`. Return `ok`, or the first failure as `forward: OUTCOME at NAME` or `return: OUTCOME at NAME`,
where `NAME` is the last router reached, or the sending host if it reached none.

There are 3 tests in `tests/test_visible.py` and more hidden ones.
