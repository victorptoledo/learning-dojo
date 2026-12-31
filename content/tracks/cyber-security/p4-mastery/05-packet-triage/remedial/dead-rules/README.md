# Dead Rules

Practice for *Packet Triage*. A firewall reads its rules from the top, and the **first** one that fits decides. Over the years, somebody writes "block this bad network" below "allow everything to port 443", and thinks that it is blocked. Write `rules.py`, which finds such rules without any packet.

```python
class Rule(NamedTuple):
    name: str
    action: str          # "allow" or "deny"
    source: str          # a network such as "10.0.0.0/8"
    ports: range         # range(443, 444) is only port 443
    protocol: str        # "tcp", "udp" or "any"
```

- **`covers(a, b)`** is `True` when every packet that fits `b` also fits `a`: the network of `b` is inside the one of `a`, the ports of `b` are inside those of `a`, and the protocol is the same or `a` has `any`. An IPv4 and an IPv6 network never cover each other.
- **`dead(rules)`** returns a list of `Finding(rule, by, kind)`, in the order of the rules, for each rule that is covered by **one** earlier rule. `by` is the name of the first such rule. `kind` is `"useless"` when both have the same action: you can delete it. It is `"ignored"` when the actions are different: this one is dangerous, because somebody
  believes in it.
- **`open_to_all(rules, port, protocol)`** answers the question of the boss: can **everybody** on the internet (`0.0.0.0/0`) reach this port? Go through the rules from the top. An `allow` rule for everybody that fits: `True`. A `deny` rule for everybody that fits: `False`. Other rules decide only for some people: go on. At the end: `False`,
  because what is not allowed is denied.

A rule with an empty range of ports fits nothing: it is dead in another way. Raise `ValueError` for it, in all three functions, and also for a text that is not a network.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
