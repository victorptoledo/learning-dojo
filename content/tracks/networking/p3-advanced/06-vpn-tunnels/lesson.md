# VPNs, Tunnels and Overlays

A tunnel puts a packet inside another packet. The networks at both ends believe that they are neighbours,
and what is between them, even the whole internet, becomes a cable. The idea is behind company VPNs, cloud
networks and Kubernetes.

```text
[ IP office-gw -> cloud-gw | UDP | encrypted: [ IP 10.10.0.7 -> 10.20.0.9 | TCP | data ] ]
  outer packet: what the internet sees          inner packet: what the hosts sent
```

## Two shapes

- **Site to site**: two gateways join two networks. The hosts know nothing about it; they only need a *route*.
- **Remote access**: each laptop is one end. It gets an address of the company's network.

And two ways to route from the laptop: a **full tunnel** sends everything through the company (`0.0.0.0/0`); a **split tunnel** sends only the
company's networks. Split is faster and cheaper, full gives more control. In both, think about DNS: internal names need the internal resolver.

## WireGuard

Small, fast, in the Linux kernel. Every peer is a public key, and there is almost nothing to choose:

```ini
[Interface]                         # the office gateway
PrivateKey = <office private key>
Address = 10.99.0.1/30
ListenPort = 51820

[Peer]                              # the cloud gateway
PublicKey = <cloud public key>
Endpoint = 198.51.100.20:51820
AllowedIPs = 10.99.0.2/32, 10.20.0.0/16
PersistentKeepalive = 25
```

**AllowedIPs** does two jobs. Going out it is a routing table: packets for these addresses are encrypted for this peer. Coming in it is a filter: a packet from this
peer with any other source is dropped. Most "the handshake works but nothing passes" cases are an address missing here.

WireGuard uses UDP and does **not answer** a packet that it cannot authenticate, so a scan finds nothing. `wg show` tells you the last handshake and the bytes in each
direction. `PersistentKeepalive` keeps the NAT's memory alive when one end is behind one.

## IPsec

The older standard, spoken by every firewall and cloud VPN gateway. Two steps: **IKEv2** (UDP 500 and 4500) agrees on keys, and **ESP** carries the data. Both sides must have the
**same** proposals (encryption, integrity, DH group, lifetimes) and the same networks (*traffic selectors*); a difference is the usual reason why it does not come up, or drops each hour when the
keys are renewed. Choose it when the other side is someone else's equipment.

## The MTU problem

The outer headers take space. With a 1500-byte link:

| Tunnel | Overhead | Inner MTU |
| --- | --- | --- |
| WireGuard over IPv4 | 60 | 1440 (1420 is the default, safe for IPv6) |
| IPsec ESP | about 50 to 75 | about 1400 |
| VXLAN | 50 | 1450 |
| GRE | 24 | 1476 |

A packet that is too big should produce an ICMP *fragmentation needed* and the sender should adapt (**path MTU discovery**). If a firewall drops that ICMP, you get a
**black hole**: small packets pass, large ones vanish. The signature is unmistakable once you know it: ping works, the TCP connection opens, SSH logs in, and then it **hangs on the first large answer**.

```bash
ping -M do -s 1392 10.20.0.9        # do not fragment; 1392 + 28 = a packet of 1420 bytes
ip link set wg0 mtu 1420            # fix 1: the right MTU on the tunnel
nft add rule inet filter forward tcp flags syn tcp option maxseg size set rt mtu   # fix 2: clamp the MSS
```

**MSS clamping** rewrites the option in passing SYNs, so that both ends never send a segment that does not fit. It is the usual cure at a gateway for hosts that you do not control.

## Overlays

Clouds and Kubernetes run thousands of virtual networks over one physical network with the same trick, normally **VXLAN** or Geneve over UDP. The next
phase looks inside.

## Small tunnels: SSH

```bash
ssh -L 5433:db.internal:5432 bastion    # local port 5433 -> the database, seen from the bastion
ssh -D 1080 bastion                     # a SOCKS5 proxy: the browser goes out through the bastion
ssh -R 8080:localhost:3000 server       # publish my local port 3000 on the server
```

Perfect for an hour of work; not infrastructure.

## Is a VPN what you need?

A classic VPN puts a laptop *inside* the network, and from there it can often reach too much. The alternative is access **per application**, with the user's identity and the state of
the device checked at each request (an identity-aware proxy, *zero trust network access*). Mesh VPNs built on WireGuard, such as Tailscale, are in the middle: direct tunnels between devices with central rules. Keep the site-to-site VPN for
networks; think twice before giving people one.

## Summary

- A tunnel is a packet in a packet; the hosts only need a route to it.
- In WireGuard, AllowedIPs is the routing table and the filter; IPsec needs equal settings on both sides.
- Every tunnel lowers the MTU: set it, let ICMP through, and clamp the MSS at gateways.
- Prefer access per application for people, and tunnels for networks.

## Further reading

- WireGuard, "Conceptual Overview" and the whitepaper: <https://www.wireguard.com/>
- RFC 7296, "Internet Key Exchange Protocol Version 2": <https://www.rfc-editor.org/rfc/rfc7296>
- RFC 8899 and RFC 4821, path MTU discovery without depending on ICMP: <https://www.rfc-editor.org/rfc/rfc8899>
- Cloudflare, "Path MTU discovery in practice": <https://blog.cloudflare.com/path-mtu-discovery-in-practice/>
- NIST SP 800-77 Rev. 1, "Guide to IPsec VPNs": <https://csrc.nist.gov/pubs/sp/800/77/r1/final>
