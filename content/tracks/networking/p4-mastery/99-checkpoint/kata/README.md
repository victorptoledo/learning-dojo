# Final Exam: Review a Network Change

"It is only one route." Most large outages begin with a change like that. Before a change goes
in, a good team asks three questions: is the new configuration sound, what does it break, and
does the network still survive losing a link? Write the tool that answers them in `change.py`. The
`ipaddress` module is allowed and the dataclasses are given.

- `Router(interfaces, routes, acl)`: `interfaces` maps a **link** name to this router's address on it
  (`"10.0.0.1/30"`). `routes` is a list of `Static(prefix, via, metric)`. `acl` is a list of
  `Rule(action, src, dst, port)`, where `port` `None` means any.
- `Config(routers, hosts)`: `hosts` maps a name to `Host(link, address, gateway)`.
- `Flow(src, dst, port)`: names of hosts.

## 1. `problems(config) -> list[str]`

What is wrong with a configuration by itself, sorted as text:

- `duplicate address ADDRESS on LINK`: two interfaces (routers or hosts) of the link have it;
- `mismatched prefix on LINK`: the interfaces of a link are not all in the same network;
- `overlap: LINK and LINK`: two links whose networks overlap (names in alphabetical order; compare
  the network of each link's first interface, routers before hosts, skipping links with mismatched prefixes);
- `ROUTER: next hop ADDRESS is not on any link`: a static route whose `via` is not inside the network of one of the
  router's interfaces;
- `ROUTER: next hop ADDRESS is itself`.

## 2. `trace(config, flow, down=frozenset()) -> Path`

`Path(outcome, routers)`, with the names of the routers crossed. `down` holds the names of links that
do not work: an interface on such a link does not exist, for connected networks and next hops alike.

- A host sends directly to a destination in its own network, and otherwise to its gateway. Links do
  the delivery: an address answers only if it is on the **same link** (and the link is up).
- A router applies its `acl` to every packet it is about to forward: the first match decides, and **no match
  means permit**. Then it looks for a route: longest prefix first, then a connected network over a static route, then the
  lowest `metric`, then the lowest `via` as a number. A static route whose `via` is not on a network of an up interface is
  not considered. That is how a **floating** backup route with a high metric takes over.
- `outcome` is `delivered`, `denied`, `no route`, `unreachable` (nobody on the link has the next address,
  or the host's own link is down) or `loop` (a router is about to be visited twice). `routers` includes the one
  where it stopped; for a loop, do not repeat it.

## 3. `works(config, flow, down=frozenset()) -> bool`

Both the flow and its reply are `delivered`. The reply goes from `dst` to `src`; ACLs with a port do not match it
(its port is the client's high port), so trace it with port `None`: a rule with a port never matches port `None`.

## 4. `review(before, after, flows) -> Review`

- `problems`: those of `after` that `before` did not have;
- `broken`: flows that worked and no longer do; `fixed`: the opposite;
- `moved`: flows that work in both but whose forward path changed;
- `fragile`: pairs `(link, flow)`, in order of link name and then of `flows`: flows that work in `after`, stop working when that one link is
  down, and did **not** depend on that link in `before` (in `before` the flow worked with and without it). Ignore the links where the two hosts live;
- `verdict`: `reject` when there are new problems or broken flows, `needs review` when there are moved or
  fragile flows, otherwise `approve`.

Every list of flows keeps the order of `flows`.

There are 3 tests in `tests/test_visible.py` and more hidden ones. `tests/campus.py` is their network.
