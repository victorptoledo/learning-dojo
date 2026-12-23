Now the question that pays for the laboratory: does the traffic fit, today and with each failure? Add:

```python
@dataclass(frozen=True)
class Demand:
    source: str
    address: str
    mbps: float


@dataclass(frozen=True)
class Failure:
    name: str  # of a node or a link; "" when nothing has failed
    lost: tuple[Demand, ...]
    overloaded: tuple[tuple[str, str, float], ...]  # (from, to, Mbit/s), sorted
```

- **`parse_demands(text, topology) -> list[Demand]`**: lines `node address mbps`, with `#` for comments. A wrong number of words, an unknown node, a bad address, or a number that is not finite and greater than 0 is a `ValueError` beginning with `line N: `.
- **`load(topology, demands, down=frozenset()) -> tuple[dict, list]`**: a dict from `(from, to)` to Mbit/s, only with the directions in use, and the list of demands with no route. A demand is many flows, so **each node divides what it receives equally among its hops**. Demands whose source is down are ignored: there is nobody to send them. The model must be correct when paths separate and join again, and must not follow every path one by one: with 30 diamonds in a row there are more than a thousand million.
- **`study(topology, demands) -> list[Failure]`**: first the network with nothing down (`name` `""`), always; then, in order of name, each single node or link whose failure loses demands or loads a direction with **more** than its capacity (allow 0.000001 for rounding).

And `main(argv=None) -> int`, for `python lab.py topology.txt demands.txt`:

```text
now: ok
without bh-rj:
  lost: bh -> 10.1.0.9 (200 Mbit/s)
  overloaded: poa -> sp (1200 Mbit/s)
```

The Mbit/s of a demand are written with `:g`, and those of a link without decimals. The result is 0 if there is no problem at all, 1 if there is any, and 2, with `lab: ` and the error on the standard error, when a file cannot be read or is wrong. In a pipeline, that number
stops a bad change before it reaches the network.
