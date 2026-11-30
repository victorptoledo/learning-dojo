Add `Nat(public_ip, clock, ports=range(40000, 40100), timeout=60.0)`, the box between a home
network and the internet. `clock()` returns the time in seconds.

| Method | Does |
|---|---|
| `outbound(proto, src, sport, dst, dport) -> (public_ip, public_port)` | a packet from the private endpoint `(src, sport)` to `(dst, dport)` |
| `inbound(proto, src, sport, public_port) -> (private_ip, private_port) \| None` | a packet from `(src, sport)` to the public port |
| `active() -> int` | how many mappings are alive |

Rules:

- **Mapping:** the first packet of a private endpoint (per protocol) takes the **lowest free**
  public port of that protocol; later packets of that endpoint use the same port, whoever they
  are sent to. `udp` and `tcp` ports are separate.
- **Filtering:** an inbound packet is let through only when the mapping has sent a packet to
  exactly that address **and** port; everything else is `None`.
- **Timeout:** a mapping with no packet, in or out, for `timeout` seconds or more is gone and
  its port is free again. Every method forgets expired mappings first.
- With no free port, a new endpoint is a `ValueError` `no free port`.

> [!TIP]
> Two dictionaries, one keyed by the private endpoint and one by the public port, make both
> directions one lookup.
