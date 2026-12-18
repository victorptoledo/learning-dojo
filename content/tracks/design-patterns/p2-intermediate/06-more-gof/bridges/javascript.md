---
from: javascript
status: draft
concept: "Bridge, Flyweight, Mediator, Memento, Iterator, Interpreter"
from_way: "Generators, Object.freeze, #private fields, event buses."
native_way: "The same patterns, named, with the Java shapes the track uses."
sensei_tip: "A Redux store is a mediator plus mementos (each state is an immutable snapshot); `*[Symbol.iterator]()` makes any class work with for...of and spread."
---

| Pattern | JavaScript / TypeScript |
| --- | --- |
| Bridge | a class holding an interface-typed field |
| Flyweight | a `Map` of frozen objects |
| Memento | `#private` fields or a `WeakMap` |
| Iterator | `*[Symbol.iterator]()` |
| Interpreter | node classes, or a parser library |
