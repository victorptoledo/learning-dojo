---
from: python
status: draft
concept: "Inheritance, RTTI and lookup"
from_way: "Multiple inheritance with the MRO and super(), isinstance and type() checks, pdb."
native_way: "Multiple inheritance with explicit virtual bases, dynamic_cast and typeid, compile-time specialisation, and gdb."
sensei_tip: "Python's MRO always shares one copy of a common base; in C++ you get two copies unless you inherit virtually, and the most derived class must construct the shared base."
---

| Python | C++ |
| --- | --- |
| diamond with one `object` base, MRO | `virtual` inheritance |
| `isinstance(x, Sensor)` | `dynamic_cast<Sensor*>` |
| `type(x) is Sensor` | `typeid(x) == typeid(Sensor)` |
| `functools.singledispatch` | overloads, specialisations, ADL |
| pdb | gdb |
