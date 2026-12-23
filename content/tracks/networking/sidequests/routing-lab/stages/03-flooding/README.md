Until now somebody gave you the map. Real routers draw it: each one announces only its own links, and passes on the announcements of the others. Add:

```python
@dataclass(frozen=True)
class Lsa:
    """What a router says about itself."""

    origin: str
    sequence: int
    links: tuple[tuple[str, int], ...]  # (neighbour, cost), sorted
    nets: tuple[Net, ...] = ()
```

Write `Router(name, nets=())`. `router.database` maps each origin to its newest `Lsa`; at the beginning it has its own, with sequence 1, no links and its `nets`. The methods **return** the messages to send, as a list of `(neighbour, lsa)`. The tests
deliver them, in strange orders and sometimes twice.

**To flood** an LSA is to send it to all the current neighbours, except the one that it came from. To **originate** is to make a new LSA of its own, with the next sequence number and the current links, store it and flood it.

| Method | Does |
| --- | --- |
| `link_up(neighbour, cost)` | the link works, or its cost changed: originate. If the neighbour is new, also send it all the LSAs of others, because it may know nothing. With the same cost as before, nothing |
| `link_down(neighbour)` | originate without it. If there was no such link, nothing |
| `receive(neighbour, lsa)` | see below. From someone who is not a neighbour now, nothing |
| `view()` | the `Topology` that it knows |
| `table()` | its routing table, from that view |

**`receive`** compares with the LSA of the same origin in the database:

- it is new, or has a higher sequence: store and flood it;
- exactly the same: nothing. This is what ends the flood;
- it is older: send ours back to that neighbour, who has old news. Do not flood;
- its origin is **this router**, and it is not the one that we have, with a sequence equal to ours or higher: it is from before we restarted. Nobody would believe our low numbers, so originate with a sequence **above** it.

(Another origin, the same sequence and different content: ignore it.)

**`view()`**: the nodes are the origins in the database. A link exists only when **both** ends announce it: a router that died cannot withdraw its own links, but its neighbours do. Its `Link` has the names in alphabetical order, each cost from the end that announces it, and the default capacity; `links` are ordered by names, and `nets` by origin.
