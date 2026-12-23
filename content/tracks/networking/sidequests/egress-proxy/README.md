# Sidequest: Egress proxy

Your servers do not need the whole internet: they need a package registry, a payments API and little else. An attacker who gets into one of them,
or a dependency with bad intentions, needs a way **out**. Many companies force all outgoing traffic through one door, with a list of who may go where, and a log. In this sidequest you build that door, in `egress.py`, speaking **SOCKS5** (RFC 1928),
which curl, browsers, ssh and most libraries already know. Four stages:

1. **Protocol:** the messages of SOCKS5 as functions over bytes, without sockets.
2. **Relay:** an asyncio proxy that copies in both directions, whatever the speed and the order in which the sides finish.
3. **Policy:** users, rules by name, network and port, and the trick with DNS that defeats naive allow-lists.
4. **Service:** limits, idle connections, an access log, a clean shutdown and a command line.

How it is checked: pytest calls the names in each stage README, and from stage 2 runs your proxy and small servers on the loopback interface. `ruff` checks
the style. Run `uv run pytest` locally.

When you are done, `[A]` copies a review prompt: ask how someone inside could still get data out through the domains that you allow, and which other forms of an internal
address (NAT64, 6to4, a redirect) your policy should think about.
