# Operating Networks: Design, Change and Monitoring

Building a network takes weeks, and it lives for years. What decides whether it is a good one is not the diagram of the first day,
but how it fails, how it changes and what it tells you.

## Design for the failure

Ask of every part: *what happens when this dies on a Friday night?*

- **No single point of failure**, followed through to the end: two routers, on two power supplies, with two providers whose fibres do **not** share
  the same trench. Ask the providers; they often do.
- **Room for the survivor.** Two links at 70% are not redundant: when one fails, the other needs 140%. Keep each below half.
- **Simple beats clever.** Repeat the same block in every site. What you can explain on one page can be repaired by someone who was asleep.
- **Limit the damage.** Zones, areas and small layer 2 domains keep a fault where it started.
- **Test it.** A failover that has never been exercised does not work. Unplug it in daylight, on purpose, with everyone warned.

A useful measure is *N+1*: with any one element removed, does each important flow still work? The final exam asks exactly that.

## One source of truth

- Addresses, VLANs, devices and links live in **one** place (an IPAM such as NetBox, or files in Git), and everything else is *generated*
  from it: configurations, DNS, firewall rules, monitoring.
- **Configuration as code**: Terraform for clouds; Ansible, Nornir or the vendor's API (NETCONF, gNMI) for devices. Changes go through a pull request, with automatic checks: overlaps, next hops that do not exist, rules that open
  `0.0.0.0/0`. Tools such as **Batfish** simulate the whole network from its configuration files.
- **Look for drift**: compare every night what runs with what is written. The emergency change made by hand at 3 a.m. must go back to the source the next day.

## Changing without fear

Most serious outages begin with a change. A good plan fits on a page:

1. **What and why**, and which flows can be affected.
2. **Before**: save the configuration, note the current state (routes, sessions, traffic).
3. **Steps**, small ones, each with a **check** that has an expected result.
4. **The way back**, already written and tested, and the condition or time that triggers it.
5. **After**: what you watch, and for how long.

Begin where it hurts least: one device, one site, then the others. And do not saw off the branch you are sitting on:

- keep **out-of-band** access (a console on a separate connection), because the network you are changing is the one that brings you there;
- use automatic rollback: `commit confirmed 5` on Juniper, or a scheduled `at now + 5 minutes` that restores the old rules unless you cancel it.

## What to measure

| Source | Answers | Does not say |
| --- | --- | --- |
| **counters** (SNMP, gNMI): bits, errors, drops | is a link full or faulty? | who fills it |
| **flows** (NetFlow, IPFIX, sFlow, cloud **flow logs**): who, to whom, how much | who fills it? was it accepted or rejected? | what they said |
| **active probes**: connect, resolve, fetch, from several places | does it work **for the user**? | why not |
| **routing state**: BGP sessions, number of prefixes | is a path missing? | |
| **logs** | what did the device do? | |

Alert on **symptoms** that a person must act on (a probe that fails, loss over 1%, a lost BGP session with no backup), not on every busy link. Watch *slow* limits too: certificate expiry, free addresses,
NAT ports, conntrack entries, and link growth against the months it takes to buy a bigger one. Look at the 95th percentile, by which traffic is often billed, and not at the daily average.

Cloud flow logs are the quickest answer to "is it the firewall?": a line with `REJECT` and the two addresses. They cost money by volume, so sample them or keep them for a short time.

## Attacks on capacity

A **DDoS** fills your link, your state tables or your application. By the time it reaches your firewall it is too late: the pipe is full. The defence is upstream: a CDN or a *scrubbing* provider with more capacity than the attack, your origin's address kept private, and
as a last resort *blackholing*: asking the provider to drop everything to one address to save the rest. Agree on all this before you need it. And do not be a weapon: block forged source addresses from leaving your network (BCP 38).

## For the person at 3 a.m.

- A **diagram** per layer (physical, addresses, traffic flows), dated and generated if possible.
- A **runbook** for each alert: what it means, how to confirm it, what to do, whom to call.
- Providers' circuit numbers and phone numbers, **somewhere that works when the network does not**.
- After each incident, a **blameless review**: what made it possible, what made it long, and one or two changes that will really be made.

## Summary

- Every important flow must survive the loss of any one part, with capacity to spare, and it must be tested.
- One source of truth, generated configurations, automatic checks and a hunt for drift.
- A change has small steps, checks, a written way back and access that does not depend on it.
- Counters say how much, flows say who, probes say whether users are fine.
- Prepare for DDoS upstream, and write for the person on call.

## Further reading

- Google, *Site Reliability Engineering*, "Monitoring Distributed Systems": <https://sre.google/sre-book/monitoring-distributed-systems/>
- RFC 7011, "IP Flow Information Export (IPFIX)": <https://www.rfc-editor.org/rfc/rfc7011>
- Batfish, network configuration analysis: <https://batfish.org/>
- NetBox documentation: <https://netboxlabs.com/docs/netbox/>
- BCP 38 / RFC 2827, "Network Ingress Filtering": <https://www.rfc-editor.org/rfc/rfc2827>
