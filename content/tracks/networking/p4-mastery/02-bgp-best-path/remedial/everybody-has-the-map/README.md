# Everybody Has the Map

Practice for *BGP Best Path*. Between companies, routers tell each other only results. **Inside** of one company they use a protocol such as OSPF: each router tells all others about its own cables. So all have the same map, and each one calculates the shortest ways itself. Write `linkstate.py`.

`says` is the map: a dictionary from the router to its neighbours and their **costs**, as this router has told it: `{"a": {"b": 10, "c": 5}, "b": {"a": 10}, …}`. The two directions of a cable can have different costs.

**`links(says) -> dict`** returns the same map with only the good links: a link counts only when **both** ends tell about it. A router that has crashed cannot say anything, but its neighbours still can, for some seconds. Routers without any good link stay, with an empty dictionary.

**`table(says, me) -> dict[str, Way]`**: for each other router that can be reached, `Way(cost, via)`. `cost` is the sum along the shortest way. `via` is the sorted tuple of **all** neighbours that are a first step on a way with this cost: the traffic is shared between them. An unknown `me`: `KeyError`.

**`overloaded(says, router) -> dict`** returns a new map for a router that wants to go into maintenance: it tells the highest cost, 65535, for all its links. Then nobody goes **through** it, but it can still be reached. The other directions stay. The old map stays too.

**`changes(before, after, me) -> list[str]`** says what a new map means for me, sorted by the name of the router: `c: via b, d → via d`, `e: gone`, `f: new, via b`. A new cost with the same `via` is not in the list.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
