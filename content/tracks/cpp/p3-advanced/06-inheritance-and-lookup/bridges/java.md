---
from: java
status: draft
concept: "Inheritance, RTTI and lookup"
from_way: "One superclass plus many interfaces, instanceof and getClass(), generics erased at run time, a debugger in the IDE."
native_way: "Multiple inheritance of classes with state (virtual bases for diamonds), dynamic_cast and typeid, templates specialised per type at compile time, and gdb or lldb."
sensei_tip: "dynamic_cast<T*>(p) != nullptr is instanceof; typeid(x) == typeid(T) is x.getClass() == T.class. Template specialisation has no Java equivalent: generics cannot change behaviour per type argument."
---

| Java | C++ |
| --- | --- |
| `implements A, B` | inherit several abstract classes |
| `x instanceof Sensor s` | `if (auto* s = dynamic_cast<Sensor*>(x))` |
| `x.getClass() == Sensor.class` | `typeid(*x) == typeid(Sensor)` |
| generics (erased) | templates, specialised per type |
| IDE debugger, jdb | gdb, lldb |
