---
from: go
status: draft
concept: "Inheritance, RTTI and lookup"
from_way: "Struct embedding, implicit interfaces, type assertions and type switches, Delve."
native_way: "Base classes (possibly several, virtual for diamonds), dynamic_cast and typeid, specialised templates and gdb."
sensei_tip: "A Go type assertion v.(Actuator) on an interface value is a cross-cast: dynamic_cast<Actuator*>(sensor) asks the same question of a C++ object."
---

| Go | C++ |
| --- | --- |
| embedding | inheritance or composition |
| `a, ok := v.(Actuator)` | `dynamic_cast<Actuator*>(p)` |
| `switch v.(type)` | `typeid` comparisons, or better, virtual functions |
| generics with constraints | templates, concepts, specialisation |
| Delve | gdb |
