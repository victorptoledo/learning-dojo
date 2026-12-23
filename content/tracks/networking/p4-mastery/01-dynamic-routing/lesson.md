# Dynamic Routing: OSPF, BGP and the Internet

Static routes do not see a failure two hops away, and nobody can write by hand the more than one million prefixes of the
internet. So routers tell each other what they can reach. How they do it depends on one question: do they
**trust** each other?

## Inside: link state

Within one organisation everyone wants the same thing, the shortest working path. In **OSPF** and **IS-IS**:

1. each router says *hello* to its neighbours, and notices in seconds when one goes silent;
2. it announces its links and their **costs** to everyone (*flooding*), with a sequence number so that old news is ignored;
3. so all of them hold the same **map**, and each runs Dijkstra's algorithm on it.

A failure is flooded, everyone recalculates, and traffic moves in under a second when well tuned. While the maps differ, short *micro-loops* are possible. Large
networks are divided into **areas**, to keep the map small. Costs are your steering wheel: raise the cost of a link before working on it and the traffic leaves by itself.

## Between: BGP

Between companies, no one shows the map. The internet is some 80,000 **autonomous systems** (AS): providers, clouds, universities. **BGP** lets one tell another, over a
TCP session (port 179), "I can reach this prefix, through this list of ASes":

```text
203.0.113.0/24   AS path: 64500 64496      next hop 198.51.100.1
                          neighbour origin
```

The AS path prevents loops (if you see your own number, reject it) and gives a rough length. But the choice is made by **policy**, in this order:

| Step | Prefer | Used for |
| --- | --- | --- |
| 1. local preference | the highest | **your** policy: which exit to use |
| 2. AS path | the shortest | |
| 3. origin, MED | the lowest | a hint from a neighbour with several links to you |
| 4. external over internal, nearest exit | | leave my network as soon as possible (*hot potato*) |
| 5. router ID | the lowest | a tie-break |

And before all of them, in forwarding: **the longest prefix wins**.

## Follow the money

- A **provider** sells you *transit*: access to everything. You are its **customer**.
- **Peers** exchange their own and their customers' traffic for free, often at an *internet exchange* (IX.br in São Paulo is one of the largest in the world).

So the rules nearly everybody follows: prefer routes from customers (they pay), then peers (free), then providers (you pay). And **announce** to peers and
providers only your own routes and your customers'. Announcing one provider's routes to another makes you carry traffic between
them for free: a **route leak**.

You control your outgoing traffic with local preference. For incoming traffic you can only *suggest*: a longer path (*prepending*), **communities**
(labels with a meaning that the provider publishes), or more specific prefixes.

## When it goes wrong

BGP believes what it hears.

- A **hijack** announces someone else's prefix, by mistake or for theft. A more specific prefix wins everywhere at once: in 2008, a /24 meant to block YouTube
  inside Pakistan took it down for the world.
- A **leak** sends the traffic of others through a network that cannot carry it.
- **Your own mistake**: in October 2021 a maintenance command disconnected Facebook's backbone, its DNS sites withdrew their
  routes, and the company disappeared for six hours. The tools for repairing it were on the same network.

The defences:

- **RPKI**: the owner of a prefix signs a **ROA**, "AS 64496 may announce 203.0.113.0/24, up to /24". Networks that validate drop
  *invalid* routes. It proves the **origin**, not the path. Set `maxLength` to what you really announce, not to /24 "just in case".
- **ASPA**, still being standardised, publishes who your providers are, to detect leaks; **BGP roles** (RFC 9234) mark a session
  as customer, provider or peer so that routers refuse to leak.
- Filters: accept from each customer only its prefixes, and set a maximum number of prefixes per session.

## Anycast

If you announce the **same** prefix from many places, each user reaches the nearest one (in BGP's terms). Public DNS servers and CDNs work this way: failure of a site means withdrawing its
route. The nearest site can change in the middle of a connection, rarely, so it suits short exchanges best.

## Will I ever use it?

More than you think. Direct links and VPNs to clouds (AWS Direct Connect, site-to-site VPN) speak BGP; data centre switches use it inside; Calico and MetalLB announce Kubernetes addresses with
it. With two VPN tunnels and BGP, failover is automatic; with static routes, it is you at 3 in the morning.

## Summary

- OSPF and IS-IS: a shared map, shortest path, quick repair, inside one organisation.
- BGP: promises with a path, chosen by policy, between organisations.
- Customers before peers before providers; never announce one provider to another.
- The longest prefix beats everything, which is what makes hijacks powerful.
- RPKI validates the origin; filters and roles limit leaks.

## Further reading

- RFC 4271, "A Border Gateway Protocol 4": <https://www.rfc-editor.org/rfc/rfc4271>
- RFC 7454, "BGP Operations and Security", and MANRS: <https://manrs.org/>
- Peterson and Davie, *Computer Networks: A Systems Approach*, "Routing" and "Global Internet": <https://book.systemsapproach.org/internetworking/routing.html>
- Cloudflare, "Understanding how Facebook disappeared from the Internet": <https://blog.cloudflare.com/october-2021-facebook-outage/>
- APNIC Blog, "RPKI's 2025 year in review": <https://blog.apnic.net/2026/02/20/rpkis-2025-year-in-review/>
