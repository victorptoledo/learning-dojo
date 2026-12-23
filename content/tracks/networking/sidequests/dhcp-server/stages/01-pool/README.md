Write `Pool`, the memory of the server. MAC addresses are texts such as `"02:00:00:00:00:01"`; addresses are `IPv4Address`;
`now` is a number of seconds.

`Pool(network, first, last, lease=3600, reservations=None)` hands out `first` to `last`, both included. The range and the reserved
addresses must be usable addresses of the network (not the first nor the last), `first` cannot come after `last`, and two reservations cannot share an address: otherwise `ValueError`.
A reservation may be inside the range; then nobody else gets that address.

**`offer(mac, now, wanted=None)`** chooses an address, keeps it for this client for `OFFER_HOLD` seconds, and returns it. In this order:

1. if the MAC address has a reservation: that address, or nothing;
2. the address that this client was just offered, or that it has or had before, if it is still free;
3. the address `wanted`, if it is in the range and free;
4. the lowest address that was never leased;
5. the address whose lease ended the longest time ago.

`None` when nothing is free. An address is **free** for a client when no *other* client holds a lease or an offer that has not expired, and it is not in quarantine (see `decline`). A
lease that expires at 100 is already free at 100. A new offer replaces the client's previous one.

**`commit(mac, ip, now)`** gives or renews the lease until `now + lease` and returns the `Lease`. A client with a reservation may only have that address, and the others any free address of the range; otherwise `None`. A client has one lease: a new one replaces the old.

**`release(mac, ip, now)`** ends the lease now, but the pool remembers it (steps 2 and 5). From anyone but the owner it is ignored.

**`decline(mac, ip, now)`**: the client tested the address and somebody already uses it, perhaps a printer configured by hand. If this client holds the
address (lease or offer), forget that and give the address to nobody for `lease` seconds.

**`active(now)`** lists the leases that have not expired, ordered by address.
