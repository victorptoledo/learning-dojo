Tables are intentions. Follow a packet through them. Add:

```python
@dataclass(frozen=True)
class Trace:
    outcome: str  # delivered, no route, dead end or loop
    nodes: tuple[str, ...]
```

- **`find(routes, address) -> Route | None`**: the longest prefix of a table that contains the address (text).
- **`choose(node, hops, flow) -> str`**: one of the hops, for a flow (any text). Take `zlib.crc32` of `"{node}|{flow}"` in UTF-8, modulo the number of hops, as the position in the sorted hops. All the packets of a flow take the same path, and the name of the node is there so that not all the routers make the same choice (*polarisation*).
- **`forward(tables, source, address, flow="", down=frozenset()) -> Trace`**: from `source`, use in each node *its* table, right or wrong:
  - no route (or no table): `no route`;
  - a route without hops: `delivered`;
  - the chosen hop, or the link to it, is in `down`: `dead end`. The table has not heard of the failure yet;
  - the chosen hop was already visited: `loop`, and that node appears again at the end of `nodes`;
  - otherwise continue there. `nodes` begins with `source`.
- **`converge(before, after, order, source, address, flow="", down=frozenset()) -> list[Trace]`**: after a change, routers do not install their new tables at the same instant. Begin with the tables `before`; then the nodes in `order` change, one by one, to their table in `after` (or to an empty one if it has none there). Return the trace at the beginning and after each step.

With `converge` you can see a **micro-loop**: two routers that point at each other for some milliseconds, because one of them already knows and the other does not. It also shows why the order matters.
