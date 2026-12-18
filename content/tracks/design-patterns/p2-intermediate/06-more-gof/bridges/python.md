---
from: python
status: draft
concept: "Bridge, Flyweight, Mediator, Memento, Iterator, Interpreter"
from_way: "Generators, frozen dataclasses, the ast module, duck-typed protocols."
native_way: "The same ideas named as patterns, with the Java shapes the track uses."
sensei_tip: "A generator function is the iterator pattern in one keyword; @dataclass(frozen=True) plus a dict gives a flyweight factory; Python's own ast module is an interpreter's tree."
---

| Pattern | Python |
| --- | --- |
| Bridge | a class holding a `Protocol` object |
| Flyweight | frozen dataclass + `dict.setdefault` |
| Memento | an object with `_private` state |
| Iterator | `__iter__` with `yield` |
| Interpreter | classes per node, or `ast` |
