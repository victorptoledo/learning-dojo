Compute the routes, as OSPF does. Add this class:

```python
@dataclass(frozen=True)
class Route:
    cost: int
    hops: frozenset[str]  # the neighbours to use; empty in the node that has the network
```

**`spf(topology, root, down=frozenset()) -> dict[str, Route]`**: the cheapest way from `root` to every node that it reaches, itself included (cost 0, no hops). Remember that a link can cost more in one direction.

When several paths have the same cost, `hops` has the first step of **all** of them: that is what makes ECMP possible. A tie can appear far away and be inherited by everything behind it. With `root` down, the result is empty. It must be quick with a thousand nodes: use `heapq`.

**`table(topology, root, down=frozenset()) -> dict[IPv4Network, Route]`**: for each network that can be reached, the lowest total of the cost to a node that has it plus its cost there. This is also how *anycast* works: each router goes to the nearest one. If several nodes tie, join their
hops; but if `root` itself has the network at that lowest cost, `hops` is empty: it delivers directly.

**`tables(topology, down=frozenset()) -> dict[str, dict]`**: the table of each node that is up.
