# Subnet Planner

A new office gets one block of addresses and has to share it: 100 phones, 50 laptops, a few
printers, a link between two routers. Write the planner in `planner.py`. The standard
`ipaddress` module is allowed and recommended.

## 1. `facts(cidr) -> Facts`

`facts("10.0.5.77/26")` accepts an address with host bits set and returns the `Facts` of its
network: `network`, `netmask`, `broadcast`, `first`, `last` (strings) and `usable` (hosts).

- A normal subnet loses two addresses: the first (the network) and the last (the broadcast).
- A **/31** is a point-to-point link: both addresses are usable and `broadcast` is `None`
  (RFC 3021). A **/32** is one host: `first == last`, `usable` is 1, `broadcast` is `None`.

## 2. `smallest_prefix(hosts) -> int`

The longest prefix (smallest subnet) whose usable addresses hold that many hosts: 50 → `/26`,
2 → `/31`, 1 → `/32`, 3 → `/29`. Fewer than 1, or more than fit in a `/0`, is a `ValueError`.

## 3. `plan(block, needs) -> dict[str, str]`

`needs` maps a name to a number of hosts. Give each name the smallest subnet that fits, **the
largest subnets first** (equal sizes in alphabetical order), each at the lowest free address of
the block. The result has the names in that order. This is VLSM (variable-length subnet masks).

```python
plan("192.168.10.0/24", {"printers": 5, "phones": 100, "laptops": 50, "uplink": 2})
# {"phones": "192.168.10.0/25", "laptops": "192.168.10.128/26",
#  "printers": "192.168.10.192/29", "uplink": "192.168.10.200/31"}
```

If the needs do not fit, raise `ValueError` naming the subnet that did not fit. `block` must be
a proper network (no host bits set), else `ValueError`.

## 4. `free(block, used) -> list[str]`

What is left of `block` after the `used` subnets, as the fewest CIDR blocks possible, in address
order. A used subnet outside the block, or two that overlap, is a `ValueError`.

## 5. `summary(cidrs) -> str`

The smallest single prefix that contains every network in the list, to announce one route
instead of many: `10.1.0.0/24` and `10.1.3.0/24` give `10.1.0.0/22`. An empty list is a
`ValueError`.

There are 3 tests in `tests/test_visible.py` and more hidden ones.
