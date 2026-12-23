# Integration Kata: Why Can't It Connect?

"The app cannot reach the database." The answer is always in one of a handful of places, and
cloud providers sell a tool that finds it (AWS calls it Reachability Analyzer). Build a small one
in `reach.py`: given the configuration, say whether a TCP connection works, and if it does not,
which step stops it and **what the person will see**.

The dataclasses are given:

- `Rule(cidr, low, high, allow=True)`: matches when the *other* address is in `cidr` and the port
  is from `low` to `high`.
- `Subnet(cidr, routes, acl_in, acl_out)`: `routes` maps a prefix to a target: `"local"`,
  `"internet"`, `"nat"` or `"blackhole"`. The ACLs are lists of `Rule` that are **stateless**: the
  first match decides, and no match means deny.
- `Host(ip, public_ip, group_in, group_out, listening)`: the security groups are **stateful**, so
  they only judge who starts. Their rules only allow: any match is enough. `listening` maps a port
  to the address the program is bound to.
- `Network(subnets, hosts)`: dictionaries by name. A host is in the subnet that contains its `ip`.

## 1. `route(subnet, dst) -> str | None`

The target of the longest matching prefix, or `None`.

## 2. `explain(network, src, dst, port) -> Verdict`

`src` is the name of a host. `dst` is the name of a host, reached at its private `ip`, or an address
outside the network (such as `"203.0.113.9"`), a server that always answers. Follow the packet and return the **first** step
that stops it, as `Verdict(ok, step, symptom)`:

| # | `step` | What must be true |
| --- | --- | --- |
| 1 | `source group` | `group_out` of the source allows the destination and `port` |
| 2 | `source acl out` | `acl_out` of the source subnet allows the destination and `port`. Skip when both hosts are in the same subnet: an ACL guards the edge of a subnet |
| 3 | `source route` | the route of the source subnet fits: to a host, `local`; to an outside address, `nat`, or `internet` with a `public_ip` |
| 4 | `target acl in` | `acl_in` of the target subnet allows the source and `port` (skip in the same subnet) |
| 5 | `target group` | `group_in` of the target allows the source and `port` |
| 6 | `listening` | the target listens on `port`, bound to `0.0.0.0` or to its own `ip` |
| 7 | `return acl out` | `acl_out` of the target subnet allows the source on **every** reply port, 1024 to 65535 (skip in the same subnet) |
| 8 | `return route` | the route of the target subnet to the source is `local` |
| 9 | `return acl in` | `acl_in` of the source subnet allows the destination on every reply port (skip in the same subnet) |

- For an outside address, only steps 1, 2, 3 and 9 apply.
- "Every reply port" means that each port of the range must be allowed when the first match is
  applied: two rules may share the work, and a deny in the middle breaks it.
- `symptom` is `timeout` for every step except `listening`, which is `refused`. When everything
  passes: `Verdict(True, "ok", "connected")`.

## 3. `audit(network, expected) -> list[str]`

`expected` is a list of `(src, dst, port, should_connect)`. Return one line per difference, in
order: `SRC -> DST:PORT blocked at STEP` for one that should connect and does not, and
`SRC -> DST:PORT is open` for one that should not and does.

There are 3 tests in `tests/test_visible.py` and more hidden ones.
