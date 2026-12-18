---
from: csharp
status: draft
concept: "Inheritance, RTTI and lookup"
from_way: "Single class inheritance, interfaces, `is` and `as`, reified generics, extension methods, the Visual Studio debugger."
native_way: "Multiple inheritance, dynamic_cast (like as), typeid, template specialisation, ADL and gdb."
sensei_tip: "`x as Sensor` is dynamic_cast<Sensor*>(x); C# extension methods are found by using directives, while C++ free functions are found by ADL from the argument's namespace."
---

| C# | C++ |
| --- | --- |
| `x as Sensor` | `dynamic_cast<Sensor*>(x)` |
| `x is Sensor` | `dynamic_cast<Sensor*>(x) != nullptr` |
| `x.GetType() == typeof(Sensor)` | `typeid(x) == typeid(Sensor)` |
| extension methods | free functions found by ADL |
| Visual Studio debugger | gdb, lldb, or VS for C++ |
