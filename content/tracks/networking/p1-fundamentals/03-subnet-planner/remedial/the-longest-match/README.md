# The Longest Match

Practice for *Subnet Planner*. A router has a table: "for these addresses, send it there". Several lines can fit, and then the most **precise** one wins, the one with the longest prefix. Real tables have a million lines, so nobody goes through them one by one. Write the class `Table` in `table.py`. The `ipaddress` module is allowed.

| Method | What it does |
| --- | --- |
| `add(prefix, via)` | a new route, or another target for the same prefix. A prefix with host bits, such as `10.0.0.5/24`, is a `ValueError`: that is mostly a typing mistake |
| `remove(prefix)` | takes it away. An unknown prefix: `KeyError` |
| `lookup(address) -> str \| None` | the target of the most precise route, or `None` |
| `why(address) -> list[str]` | **all** routes that fit, the most precise one first: `10.1.0.0/16 via b`. For the person who does not believe the router |
| `useless() -> list[str]` | the prefixes that change nothing, in the order of their first address and then the larger block first |

A route is useless when, without it, **every** address would still get the same target. That is so when the next larger route around it has the same target. It is also so when more precise routes cover all of its addresses, whatever their targets are. Look at each route alone, with all others still there.

`lookup` must be fast with 100,000 routes. An IPv4 address has only 33 possible lengths of a prefix, from 32 down to 0: that is all you need to try. The route `0.0.0.0/0` fits everything: the *default route*.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
