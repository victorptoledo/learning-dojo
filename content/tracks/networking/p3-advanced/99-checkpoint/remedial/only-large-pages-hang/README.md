# Only Large Pages Hang

Practice for *Why Can't It Connect?* A VPN puts each packet **into** another packet. That needs place, and a wire has a largest size, the **MTU**, mostly 1500 bytes. A full packet plus its new envelope is too large. Small packets still go through, so everything looks fine, until somebody loads a large page. Write `tunnel.py`. All sizes are in bytes.

These layers are given in `OVERHEAD`: `ipv4` 20, `ipv6` 40, `udp` 8, `tcp` 20, `gre` 4, `vxlan` 8, `ethernet` 14, `wireguard` 32. A tunnel is a list of layers, the **outer** one first: `["ipv4", "udp", "wireguard"]`.

- **`inner_mtu(mtu, *tunnels) -> int`**: the largest packet that fits, after each of the tunnels (one can run inside of another).
- **`mss(mtu, ip="ipv4") -> int`**: the largest piece of data in one TCP packet: without the IP header and the TCP header.
- **`efficiency(mtu, *tunnels, ip="ipv4") -> float`**: how much of a full packet on the wire is real data, from 0 to 1.

**`send(path, size, df=True) -> Result`** sends one IPv4 packet over a list of `Link(name, mtu, icmp=True)`:

| `status` | When |
| --- | --- |
| `delivered` | it fits everywhere. `Result("delivered", pieces=1)` |
| `delivered` | it does not fit somewhere, but `df` (*don't fragment*) is `False`: it is cut there. `pieces` is the final number |
| `too large` | with `df`. The router before the link says so, with `at` = the name of the link and `mtu` = its size |
| `lost` | the same, but the link has `icmp=False`: a firewall eats this message. There is only `at`, for you, and the sender knows **nothing** |

Cutting: every piece has its own header of 20 bytes. The data of each piece except the last must be a multiple of **8**. A piece can be cut again later.

**`discover(path, size) -> int | None`**: what TCP does. Send with `df`. After `too large`, try again with the told `mtu`. Return the size that arrives, or `None` when a packet is `lost`: the *black hole*.

**`diagnose(path, tunnel_mss) -> str`**: `ok` when a full packet with this MSS (plus 40) can be delivered, `slow start` when it needs `discover` to find the size, and `large pages hang: set the mss to 1380` when it falls into the black hole, with the MSS that fits the whole path.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
