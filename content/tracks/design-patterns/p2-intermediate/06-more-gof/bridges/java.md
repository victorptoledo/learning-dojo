---
from: java
status: draft
concept: "Bridge, Flyweight, Mediator, Memento, Iterator, Interpreter"
from_way: "Inner Iterator classes, records as flyweights, package-private mementos, sealed interfaces for expression trees."
native_way: "The same patterns, written with records, sealed types and pattern matching."
sensei_tip: "The JDK is full of them: JDBC is a bridge, Integer.valueOf is a flyweight cache, Iterable is the iterator, java.util.regex.Pattern compiles an interpreter."
---

| Pattern | Java |
| --- | --- |
| Bridge | JDBC, SLF4J |
| Flyweight | `Integer.valueOf`, `String.intern`, enums |
| Memento | package-private snapshot class |
| Iterator | `Iterable`, `Iterator`, `Spliterator` |
| Interpreter | sealed interface + records |
