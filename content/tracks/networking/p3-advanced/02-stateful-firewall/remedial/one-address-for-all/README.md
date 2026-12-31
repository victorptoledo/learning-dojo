# One Address for All

Practice for *Stateful Firewall*. The router at home has **one** public address. It writes this address into every packet that goes out, with a port of its own, and remembers who that was. This is *NAT*. Write the class `Nat(public, ports, timeout=120)` in `nat.py`. `ports` is a `range`. A `Packet` has `src`, `sport`, `dst` and `dport`.

**`out(packet, now) -> Packet | None`**: a packet from inside to the internet.

- The first packet of `(src, sport)` gets a public port. Take **the same** number as `sport` when it is in `ports` and free. Otherwise the smallest free one. No free port: `None`, and the packet is lost.
- The same `(src, sport)` keeps its public port, **whatever** the target is. Programs for calls and games need this.
- The result has the public address and port as its source.

**`back(packet, now) -> Packet | None`**: a packet from the internet to the public address.

- It goes to the device that has this public port, with its own address and port as the target.
- But only from an address **and** port that this device has sent something to. Everybody else gets `None`: a stranger who guesses the port must not come in. (There are other kinds of NAT. This is the strict one.)
- `dst` is not the public address: `None`.

**`forward(port, src, sport)`** opens a port by hand, for a server at home. From outside, everybody can reach it, and it never times out. What `(src, sport)` sends out has this public port. A port that is in use, also by a device, is a `ValueError`. It need not be in `ports`.

**Time**: an entry is gone when `now >= last use + timeout`. Every packet that goes through, in either direction, is a use. A packet that is refused is none. Then its port is free again, and also the list of its targets is forgotten.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
