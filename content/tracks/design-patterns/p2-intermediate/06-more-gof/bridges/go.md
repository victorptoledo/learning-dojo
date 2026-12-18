---
from: go
status: draft
concept: "Bridge, Flyweight, Mediator, Memento, Iterator, Interpreter"
from_way: "Interfaces, unexported fields, range-over-func iterators, go/ast."
native_way: "The same patterns, as the track writes them in Java."
sensei_tip: "iter.Seq (Go 1.23) is the iterator pattern; unexported fields make a memento opaque for free; database/sql is a bridge to drivers."
---

| Pattern | Go |
| --- | --- |
| Bridge | `database/sql` and drivers |
| Flyweight | `map[Key]*Value` |
| Memento | struct with unexported fields |
| Iterator | `iter.Seq[T]` |
| Interpreter | node types behind an interface, `go/ast` |
