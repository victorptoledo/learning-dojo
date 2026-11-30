Add a router. `Route(network, next_hop, interface)`, `Forwarded(interface, next_hop, packet)` and
`Dropped(reason)` are frozen dataclasses with those fields.

**`RoutingTable`**

| Method | Does |
|---|---|
| `add(cidr, next_hop, interface)` | adds a route; `next_hop` is an address, or `None` for a network the router is directly connected to. A CIDR with host bits set (`10.1.2.3/24`), a bad prefix or a bad next hop is a `ValueError`. Adding a network again replaces its route |
| `lookup(address) -> Route \| None` | the route of the **longest** prefix that contains the address, whatever order the routes were added in; `0.0.0.0/0` is the default route; `None` when nothing matches. `Route.network` is the CIDR as text (`"10.1.0.0/16"`) |

**`forward(table, packet) -> Forwarded | Dropped`**, in order:

| Case | Result |
|---|---|
| `parse_ipv4` refuses the packet | `Dropped("malformed: " + its message)` |
| TTL 1 or 0: this hop would take it to 0 | `Dropped("ttl exceeded")` |
| no route | `Dropped("no route")` |
| otherwise | `Forwarded` on the route's interface, to its next hop, or to the destination itself on a connected network, with the **same bytes** except a TTL one lower and a new header checksum (options and payload untouched) |

> [!TIP]
> Routers do not rebuild packets; they patch two fields. Recompute the checksum over the header
> with the old checksum zeroed.
