# NAT and Firewalls

In theory the network only carries packets. In practice almost every path crosses a box that rewrites them
or throws them away. When a connection fails "for no reason", one of these is usually the reason.

## NAT: many hosts, one address

Private addresses cannot travel on the internet, so the router at the edge replaces them. **Source NAT** with ports
(also called PAT or *masquerade*) is what your home does:

```text
inside                                      outside
10.0.0.5:51000 -> 203.0.113.9:443    =>     198.51.100.1:40001 -> 203.0.113.9:443
10.0.0.6:51000 -> 203.0.113.9:443    =>     198.51.100.1:40002 -> 203.0.113.9:443
```

The router keeps a table, and uses it to send each reply back to the right host. Consequences:

- **Connections can only start from inside.** A packet from outside matches nothing in the table.
- To offer a service you need **destination NAT** (*port forwarding*): "port 443 of the public address goes to 10.0.0.10".
- One public address has about 64,000 ports **per destination**. A NAT gateway in front of a thousand servers that all call the same API can
  run out of them, and new connections fail at random. More addresses, or connection reuse, solve it.
- The other side sees one address for everybody: logs, rate limits and bans by IP become unfair. Internet providers do it too
  (**CGNAT**), so you may be behind two NATs.
- Two hosts behind different NATs cannot simply connect. Video calls use STUN to discover their public
  address, *hole punching* to open both sides at once, and a TURN relay when that fails.

**NAT is not a firewall.** It hides hosts as a side effect. The filter is what gives you a policy, and with IPv6 there is only the filter.

## Filtering packets

A **stateless** filter judges each packet alone, by addresses, protocol and ports. To let users browse, it must also accept
the replies, which arrive at any high port:

```text
out:  allow tcp from inside to any port 443
in:   allow tcp from any port 443 to inside ports 1024-65535      <- the rule everybody forgets
```

A **stateful** filter remembers the conversations it has accepted, so the rules only say who may **start** one. On Linux this
memory is **conntrack**:

| State | Meaning |
| --- | --- |
| `new` | the first packet of a conversation |
| `established` | belongs to one that is known, in either direction |
| `related` | connected to one, such as an ICMP error about it |
| `invalid` | does not fit anything |

A minimal nftables policy for a web server:

```text
table inet filter {
  chain input {
    type filter hook input priority 0; policy drop;
    ct state established,related accept
    ct state invalid drop
    iif lo accept
    meta l4proto { icmp, ipv6-icmp } accept
    tcp dport { 80, 443 } accept
    ip saddr 10.0.9.0/24 tcp dport 22 accept
  }
}
```

Rules are read in order and the first decision wins. Start from **default deny** and open what is needed. Filter what goes
**out** too: it is what stops a compromised server from calling home.

## The memory has limits

- **Idle timers.** The box forgets quiet conversations: 350 seconds in some cloud load balancers and NAT gateways, minutes in home routers, 5 days in Linux by
  default. Afterwards the next packet is *invalid* and is dropped, often in silence, and the program waits until its own timeout. Send keepalives more often than
  the shortest timer on the path.
- **The table can fill up.** New connections are then dropped while old ones work: "it fails for some users, some of the time". On Linux
  look for `nf_conntrack: table full` in the kernel log.
- **It must see both directions.** With asymmetric routing, the firewall sees a SYN-ACK without a SYN and drops it.

## In the cloud

| | Security group | Network ACL |
| --- | --- | --- |
| Attached to | an instance or interface | a subnet |
| Memory | stateful | **stateless** |
| Rules | allow only, all are considered | allow and deny, in order |
| Source | addresses or *another group* | addresses |

Use groups as your main tool, referring to each other ("the database accepts from the app group"), and ACLs for coarse blocks. They
are both filters *before* your machine: a rule missing there never shows in the server's own logs.

## Drop or reject?

*Drop* is silence: the client waits for its timeout. *Reject* answers with a RST or ICMP: it fails at once. Drop towards the internet, where it gives nothing away and slows scanners; reject inside your
own network, where a fast error saves hours of someone's time.

## Segmentation

Divide by function (public, application, data, administration) and allow only the flows you can explain. If one server falls, the
attacker does not get the rest for free. **Zero trust** takes the idea to the end: being inside the network proves nothing, and each request
shows who it is (mTLS, short-lived identities) even between neighbours.

## Summary

- Source NAT shares an address and needs a table; destination NAT publishes a service.
- Stateless filters need rules for the replies; stateful ones remember who started.
- The memory expires and fills up: keepalives, connection reuse and monitoring.
- Default deny, in both directions; security groups first, ACLs for coarse blocks.

## Further reading

- RFC 3022, "Traditional IP Network Address Translator": <https://www.rfc-editor.org/rfc/rfc3022>
- nftables wiki: <https://wiki.nftables.org/wiki-nftables/index.php/Main_Page>
- Linux kernel, "Netfilter Conntrack Sysfs variables": <https://docs.kernel.org/networking/nf_conntrack-sysctl.html>
- Tailscale, "How NAT traversal works": <https://tailscale.com/blog/how-nat-traversal-works>
- NIST SP 800-207, "Zero Trust Architecture": <https://csrc.nist.gov/pubs/sp/800/207/final>
