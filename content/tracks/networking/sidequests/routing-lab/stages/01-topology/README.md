Write the model of the network. The dataclasses are given.

```text
node  sp rj bh poa        # one or more names per line, with no hyphens
link  sp rj  cost 10  back 15  capacity 10000
link  rj bh  cost 5
net   10.1.0.0/16  sp
net   0.0.0.0/0    poa  cost 100
```

**`parse(text) -> Topology`**

- `#` starts a comment. The nodes must appear before the lines that use them.
- `link`: `cost` is from the first node to the second (default 1), `back` the opposite (default: the same as `cost`), and `capacity` is in Mbit/s in each direction (default 1000). They are whole numbers from 1, in any order.
- `net`: the node is directly connected to this IPv4 network, at an extra `cost` from 0 (default 0). Several nodes may have the same network.
- `nodes` is sorted; `links` and `nets` keep their order.
- `ValueError` beginning with `line N: ` for: an unknown word, a missing or repeated option, a bad number or network, an unknown node, a node declared twice, a link from a node to itself, a second link between two nodes (in either direction), or the same network twice in one node.

`Link.name` has the two names in alphabetical order with a hyphen: `rj-sp`. In every function from here on, `down` is a set with names of nodes and links that do not work. A node that is down takes its links with it.

**`neighbours(topology, node, down=frozenset()) -> dict[str, int]`**: the cost from the node to each neighbour that it can use.

**`islands(topology, down=frozenset()) -> list[list[str]]`**: the groups of nodes that can reach each other. Each group is sorted, and so is the list. Nodes that are down are in none.

**`weak_points(topology) -> list[str]`**: the sorted names of nodes and links whose failure leaves *the others* in more groups than before. Losing the last node of a line divides nobody.
