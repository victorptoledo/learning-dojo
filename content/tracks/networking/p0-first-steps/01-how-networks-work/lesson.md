# How Networks Work: Layers, Addresses and Packets

You already use networks from code: a URL goes in, JSON comes out. This track opens the box. By
the end you will be able to plan the addresses of an office, read what a TCP connection is doing,
explain a TLS failure and say, with evidence, whether "the network" is really to blame.

## Packets, not wires

The old telephone network reserved a circuit between two people for the whole call. Data networks
do not: a message is cut into **packets**, each one carries the address of its destination, and
every device on the way decides only where to send it next. Many conversations share the same
cables, and if a path breaks the next packets may take another. The price is that a packet can
be delayed, lost, repeated or arrive out of order. Everything above that level exists to live
with it.

## Four layers

| Layer | Its question | Its unit | Its address | Examples |
| --- | --- | --- | --- | --- |
| Application | what do the programs say to each other? | message | a name or URL | HTTP, DNS, SSH |
| Transport | which program, and did it all arrive? | segment, datagram | a port | TCP, UDP, QUIC |
| Internet | which machine, across which networks? | packet | an IP address | IPv4, IPv6, ICMP |
| Link | which device on this cable or Wi-Fi? | frame | a MAC address | Ethernet, Wi-Fi |

People also use the numbers of the older seven-layer OSI model: "layer 2" is the link, "layer 3"
is IP, "layer 4" is TCP and UDP, and "layer 7" is the application. A "layer 7 load balancer" is one
that reads HTTP.

Sending adds one header per layer, like envelopes inside envelopes. Receiving removes them in the
opposite order:

```text
                          [ GET /index.html ... ]        application
                    [ TCP | GET /index.html ... ]        transport:  port 51000 -> 443
               [ IP | TCP | GET /index.html ... ]        internet:   10.0.0.5 -> 203.0.113.9
    [ Ethernet | IP | TCP | GET /index.html ... | FCS ]  link:       laptop -> router
```

The important detail is **which addresses change on the way**. The IP addresses say who is talking
to whom, so they stay the same end to end (until a NAT rewrites them, in phase 3). The MAC addresses
only say who hands the frame to whom on *this* link, so every router replaces them.

## Who does what

- A **switch** joins devices of one network. It reads the MAC addresses (layer 2).
- A **router** joins networks. It reads the IP address and picks the next hop (layer 3).
- Your **default gateway** is the router that takes everything that is not local.
- The **hosts** at both ends do the hard work: order, retries, encryption. This is the *end-to-end
  principle*: keep the middle simple and put the intelligence at the edges.

A home "router" is all of them in one box: switch, router, Wi-Fi access point, firewall, DHCP server
and DNS forwarder.

## Latency is not bandwidth

**Bandwidth** is how many bits per second fit in the pipe. **Latency** is how long one bit takes to
get there. A truck full of disks has enormous bandwidth and terrible latency.

```text
time to deliver = latency + size / bandwidth

1 MB at 100 Mbit/s, 10 ms away :  0.010 + 8,000,000 / 100,000,000 = 0.090 s   the size dominates
1 KB at 100 Mbit/s, 10 ms away :  0.010 + 8,000 / 100,000,000     = 0.01008 s the distance dominates
```

Two habits avoid most mistakes: links are sold in **bits** and files are measured in **bytes**
(divide by 8), and what a program feels is the **round-trip time** (RTT), there and back. Light in
fibre covers about 200 km per millisecond, so São Paulo to Virginia and back cannot take less than
about 75 ms, whatever you pay. More bandwidth does not fix it; fewer round trips or a closer
server do.

## Look at your own machine

| Question | Linux | macOS | Windows |
| --- | --- | --- | --- |
| my addresses | `ip -br addr` | `ifconfig` | `ipconfig /all` |
| my gateway | `ip route` | `route -n get default` | `ipconfig` |
| my DNS server | `resolvectl status` | `scutil --dns` | `ipconfig /all` |
| what does a name resolve to? | `dig +short example.com` | the same | `nslookup example.com` |
| how far is it? | `ping -c 4 example.com` | the same | `ping example.com` |
| which way? | `traceroute example.com` | the same | `tracert example.com` |

> [!NOTE]
> A host that does not answer `ping` is not necessarily down: many networks drop those packets.
> You will learn better tests in this track.

## Where this track goes

| Phase | You learn | You build |
| --- | --- | --- |
| P1 Fundamentals | switching, IPv4 and IPv6 addresses, routing | a subnet planner, an office network |
| P2 Transport and names | UDP, TCP, congestion, DNS | a congestion window, `dig`, a resolver |
| P3 The secure edge | NAT, firewalls, TLS, proxies, VPNs | a stateful firewall, an SNI router |
| P4 Mastery | BGP, data centre networks, troubleshooting, operations | a BGP router, a capture reader |

The katas are in Python and run offline: you write the decisions that network devices make, so
that no device can hide them from you.

## Summary

- Networks move independent packets that may be lost, delayed or reordered.
- Each layer adds a header with its own address: name, port, IP address, MAC address.
- IP addresses stay the same end to end; MAC addresses change at every router.
- Latency is distance and waiting, bandwidth is capacity; small messages only feel latency.

## Further reading

- Kurose and Ross, *Computer Networking: A Top-Down Approach*, chapter 1
- Peterson and Davie, *Computer Networks: A Systems Approach*, chapter 1: <https://book.systemsapproach.org/foundation.html>
- RFC 1122, "Requirements for Internet Hosts" (the four layers): <https://www.rfc-editor.org/rfc/rfc1122>
- Ilya Grigorik, *High Performance Browser Networking*, "Primer on Latency and Bandwidth": <https://hpbn.co/primer-on-latency-and-bandwidth/>
