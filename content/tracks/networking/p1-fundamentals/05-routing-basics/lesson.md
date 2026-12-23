# Routing: Next Hops, TTL and ICMP

No router knows the whole path. Each one looks at the destination, picks the next router and forgets
the packet. The internet works because those small decisions, taken one after another, agree.

## The routing table

Every host has one, not only routers:

```text
$ ip route
default via 10.0.10.1 dev eth0                     everything else: the gateway
10.0.10.0/24 dev eth0 proto kernel scope link      connected: deliver directly
10.8.0.0/16 via 10.0.10.254 dev eth0               static: this network is behind another router
```

A line says: *for destinations in this prefix, send to this next hop, through this interface*. The next
hop must itself be on a connected network.

**The longest matching prefix wins.** For `10.8.3.4`, both `default` (`0.0.0.0/0`) and `10.8.0.0/16` match,
and /16 is longer. The order of the lines means nothing. When two routes have the same prefix, the lower
**metric** (or, between routing protocols, the lower *administrative distance*) decides. You can ask the
system instead of guessing: `ip route get 10.8.3.4`.

## Where routes come from

| Source | Example | Good for |
| --- | --- | --- |
| connected | the network of each interface | automatic |
| static | `ip route add 10.8.0.0/16 via 10.0.10.254` | few networks, one way out |
| dynamic | OSPF, BGP (phase 4) | many networks, or paths that must heal by themselves |

A **floating static route** is a second route to the same prefix with a worse metric: it is only used when
the first one disappears, which happens when the *local* interface goes down. A failure two routers away is
invisible to a static route: packets keep going into the hole. Seeing it is the job of dynamic protocols.

## At each router

1. Check the packet; lower the **TTL** by 1 (IPv6 calls it *hop limit*). At 0, drop it and tell the sender.
2. Find the longest matching prefix. None? Drop it, with "destination unreachable".
3. Put the packet in a **new frame** for the next hop and send it.

The TTL exists for **routing loops**: if A sends to B and B sends back to A, the packet dies after
at most 255 turns instead of circling forever. A Linux machine must be told to behave like this:
`sysctl net.ipv4.ip_forward=1`.

## There and back are two problems

Routing looks only at the destination. The reply is a new packet with the addresses swapped, and *every router
decides again*. So:

- "A cannot ping B" may be a problem on the way **back**. Capture at B: if the request arrives, the forward
  path is fine;
- the two directions may legitimately use different paths (**asymmetric routing**). Routers do not mind, but
  a stateful firewall that sees only one direction does;
- after adding a network, add its route on **both** sides.

## ICMP: the network's own messages

| Message | Meaning |
| --- | --- |
| Echo request, echo reply | `ping` |
| Destination unreachable: network, host | a router has no route, or nobody answers on the last link |
| Destination unreachable: port | the host is alive and no UDP program listens there |
| Fragmentation needed / Packet Too Big | the packet exceeds the MTU of the next link |
| Time exceeded | the TTL reached 0 |

They are the network's error log, sent to the one who can use it. Blocking all ICMP "for security"
breaks path MTU discovery and makes every problem harder to find; limit its rate instead.

## What traceroute shows

`traceroute` sends packets with TTL 1, 2, 3... and each router that kills one reveals itself with *Time
exceeded*:

```text
 1  10.0.10.1       0.4 ms
 2  100.64.0.1      6.1 ms
 3  * * *
 4  198.51.100.17   9.8 ms
 5  203.0.113.9    10.2 ms
```

Read it with care:

- `* * *` is a router that does not answer, **not** a broken one, if later hops respond;
- a high time at one hop that does not continue at the next is only a router that is slow to write ICMP;
  what matters is a delay or a loss that **starts at a hop and stays until the end**;
- it shows only the path **there**; the replies may return another way;
- `traceroute -T -p 443` (TCP) or `mtr` (repeated, with loss per hop) are usually more useful.

## Summary

- Each router picks a next hop by the longest matching prefix, then by metric.
- Static routes see only local failures; dynamic protocols see the rest.
- The TTL ends loops, and traceroute uses it to list the path.
- Each direction is routed separately: always check the way back.
- ICMP carries the network's errors; do not block it all.

## Further reading

- RFC 1812, "Requirements for IP Version 4 Routers": <https://www.rfc-editor.org/rfc/rfc1812>
- RFC 792, "Internet Control Message Protocol": <https://www.rfc-editor.org/rfc/rfc792>
- Linux `ip-route(8)`: <https://man7.org/linux/man-pages/man8/ip-route.8.html>
- Richard Steenbergen, "A Practical Guide to (Correctly) Troubleshooting with Traceroute": <https://archive.nanog.org/meetings/nanog47/presentations/Sunday/RAS_Traceroute_N47_Sun.pdf>
