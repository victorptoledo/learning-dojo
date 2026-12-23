# Computer Networking

How packets really travel: Ethernet, IPv4 and IPv6 addressing, routing, TCP and its performance, DNS, NAT and firewalls, TLS, HTTP at the edge, VPNs, BGP, data centre and cloud networks, troubleshooting and operations.

- **Id:** `networking` · **Archetype:** `concept` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 5 phases, 28 nodes (16 lessons, 8 katas, 4 checkpoints), 6,750 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-python` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/networking/`](../../content/tracks/networking/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | Follow one request from a name to a page, and handle addresses as the numbers they are | 1 | 1 | none |
| P1 Fundamentals | Switches, IPv4 and IPv6 addresses, subnets and routes: explain why two machines can or cannot talk | 4 | 1 | 300 XP |
| P2 Transport and Names | TCP, UDP and congestion control, and DNS down to the bytes | 3 | 2 | 350 XP |
| P3 The Secure Edge | NAT, stateful firewalls, TLS, proxies, load balancers and tunnels | 4 | 2 | 400 XP |
| P4 Mastery | BGP, data centre and cloud networks, and the diagnosis and safe change of a real network | 4 | 2 | 450 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | Cable Puller |
| Yellow Belt | 300 | Packet Reader |
| Green Belt | 900 | Subnet Planner |
| Purple Belt | 1900 | Protocol Craftsman |
| Brown Belt | 3300 | Edge Engineer |
| Black Belt | 5000 | Network Architect |
| Sensei | 6400 | Master of the Paths |

## Sidequests

4: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | DHCP server for the office | 3 | `networking:P1` | dojo-python |
| N2 | Authoritative DNS server | 4 | `networking:P2` | dojo-python |
| N3 | Egress proxy (portfolio) | 4 | `networking:P3` | dojo-python |
| N4 | Routing laboratory | 5 | `networking:P4` | dojo-python |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D095** Networking is a concept track with every kata in Python on `dojo-python`: protocols and tables are modelled in memory, and only sidequests open sockets, on the loopback interface. It leaves packet paths to Computer Science and attacks to Cyber Security.

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.
