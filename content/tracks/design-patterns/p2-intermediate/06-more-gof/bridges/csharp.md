---
from: csharp
status: draft
concept: "Bridge, Flyweight, Mediator, Memento, Iterator, Interpreter"
from_way: "yield return, records, MediatR, expression trees."
native_way: "The same patterns as the track writes them in Java."
sensei_tip: "LINQ expression trees (Expression<Func<T, bool>>) are the interpreter pattern; MediatR is named after the mediator; yield return writes iterators for you."
---

| Pattern | C# |
| --- | --- |
| Bridge | abstract class holding an interface |
| Flyweight | `record` + `Dictionary` cache |
| Memento | `internal` members |
| Iterator | `IEnumerable<T>` with `yield return` |
| Interpreter | `System.Linq.Expressions` |
