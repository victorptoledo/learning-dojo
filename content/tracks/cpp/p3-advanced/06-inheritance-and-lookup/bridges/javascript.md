---
from: javascript
status: draft
concept: "Inheritance, RTTI and lookup"
from_way: "One prototype chain, mixins, instanceof, and the browser debugger."
native_way: "Several base classes with virtual bases for diamonds, dynamic_cast and typeid, and templates chosen at compile time."
sensei_tip: "Mixins copy behaviour into one prototype chain; C++ multiple inheritance keeps a separate base subobject for each base, which is why pointers to different bases of one object can have different addresses."
---

| JavaScript | C++ |
| --- | --- |
| mixins | multiple inheritance |
| `x instanceof Sensor` | `dynamic_cast<Sensor*>` |
| `x.constructor === Sensor` | `typeid(x) == typeid(Sensor)` |
| duck typing | templates, concepts, specialisation |
| DevTools debugger | gdb, lldb |
