# Inheritance, RTTI, Specialisation and Name Lookup

The polymorphism lesson used single inheritance, variants and templates. C++ has a few more
mechanisms that every experienced C++ developer meets, in library code and in old code bases:
multiple and virtual inheritance, run-time type information, template specialisation, and the
lookup rules that decide which function a call reaches. The lesson ends with debugging all of it
in **gdb**.

## Multiple inheritance

A class may have several base classes:

```cpp
class Sensor   { public: virtual double read() const = 0; virtual ~Sensor() = default; };
class Actuator { public: virtual void act(double) = 0;     virtual ~Actuator() = default; };
class Thermostat : public Sensor, public Actuator { /* both interfaces */ };
```

Inheriting several **interfaces** (abstract classes without data) is common and safe, like
implementing several interfaces in Java. Trouble starts when bases share a base with **state**:
the **diamond**.

```text
        Device            without `virtual`: Thermostat holds TWO Device parts,
        /    \            and `thermostat.id()` is ambiguous
   Sensor    Actuator
        \    /            with `virtual` inheritance: ONE shared Device part
       Thermostat
```

```cpp
class Sensor   : public virtual Device { ... };
class Actuator : public virtual Device { ... };
class Thermostat : public Sensor, public Actuator {
public:
    // The most derived class constructs the virtual base itself; the Device(...) calls in
    // Sensor's and Actuator's constructors are skipped when they are bases of Thermostat.
    explicit Thermostat(const std::string& id) : Device(id), Sensor(id), Actuator(id) {}
};
```

Virtual bases cost an extra indirection and make construction rules surprising, so prefer
composition or interface-only bases; reach for virtual inheritance when a shared stateful base
is truly one thing (as `std::basic_iostream` does with `std::basic_ios`).

## RTTI: `dynamic_cast` and `typeid`

For **polymorphic** classes (at least one virtual function), the object carries type
information at run time:

| Expression | Answers | On failure |
| --- | --- | --- |
| `dynamic_cast<Sensor*>(device)` | is this object a `Sensor`, or derived from one? | `nullptr` |
| `dynamic_cast<Sensor&>(device)` | the same, for references | throws `std::bad_cast` |
| `dynamic_cast<Actuator*>(sensor)` | a **cross-cast** to a sibling base of the same object | `nullptr` |
| `typeid(device) == typeid(Thermostat)` | is the **exact** dynamic type `Thermostat`? | `false` |
| `typeid(x).name()` | an implementation-defined (mangled) name | not portable |

`static_cast` down a hierarchy compiles to pointer arithmetic and **trusts you**; it is fast and
undefined behaviour when wrong, and it cannot cross-cast or go through a virtual base. Prefer
virtual functions to type switches; use `dynamic_cast` for optional capabilities ("does this
device also act?") at boundaries. Some projects compile with `-fno-rtti` (LLVM, game engines),
which removes both and leaves hand-written type tags.

## Template specialisation

A **full** specialisation replaces the template for one exact set of arguments; a **partial**
specialisation (class templates only) replaces it for a family:

```cpp
template <class T> struct Describe        { static std::string name() { return "value"; } };
template <>        struct Describe<int>   { static std::string name() { return "int"; } };
template <class T> struct Describe<T*>    { static std::string name() { return "pointer to " + Describe<T>::name(); } };
template <class T> struct Describe<std::vector<T>> { /* "vector of ..." */ };
```

The compiler picks the **most specialised** match; two equally good partial specialisations are
an ambiguity error. Function templates have no partial specialisation: overload them instead,
because full specialisations of function templates do not take part in overload resolution and
surprise people. The standard library is built this way: `std::hash<T>` and `std::formatter<T>`
are customised by specialising them for your type, and type traits such as
`std::is_pointer<T>` are partial specialisations with a `value` member. Concepts (C++20) often
replace specialisation for constraining overloads, but specialisation is still how you plug into
library templates.

## Name lookup and ADL

An **unqualified** call `f(x)` looks in two places:

1. ordinary lookup: the enclosing scopes and `using` declarations at the point of the call;
2. **argument-dependent lookup (ADL)**: the namespaces of the argument types, and of their
   template arguments.

ADL is why `std::cout << x` finds `std::operator<<` and why `swap(a, b)` on your type finds
`your_ns::swap`. A **qualified** call `ns::f(x)` turns ADL off. The **two-step** idiom combines a
fallback with ADL:

```cpp
template <class T>
void reset(T& a, T& b) {
    using std::swap;   // the fallback is visible
    swap(a, b);        // ADL may find a better swap in T's namespace
}
```

C++20 **customisation point objects** (`std::ranges::swap`, `std::ranges::begin`) package that
two-step in a function object, so callers can write the qualified name and still get ADL. ADL
has traps too: it can pick an unexpected overload from an argument's namespace, so keep free
functions next to their types and avoid overly generic names.

## Debugging with gdb

Compile with debug information and without heavy optimisation (`-g -O0`, or `-Og`), then:

```text
gdb ./kata_tests
(gdb) break devices.hpp:58          # or: break dojo::kind
(gdb) run --gtest_filter='Devices.*'
(gdb) bt                             # the call stack
(gdb) frame 2                        # move to a caller
(gdb) info locals                    # its local variables
(gdb) print *device                  # with `set print object on`, shows the dynamic type
(gdb) ptype device                   # the static type's layout
(gdb) next / step / finish / continue
(gdb) watch thermostat.target_       # stop when a value changes
```

`gdb -p <pid>` attaches to a running process; `gdb ./app core` opens a crash dump (enable them
with `ulimit -c unlimited`). LLDB has the same concepts with different spellings, and IDEs drive
either one. Combine with the sanitizers: AddressSanitizer reports the bad access, gdb lets you
stop just before it.

## Summary

- Multiple inheritance of interfaces is fine; a diamond with state needs virtual inheritance,
  and the most derived class constructs the virtual base.
- `dynamic_cast` asks "is it at least a ...", `typeid` asks "is it exactly a ..."; both need
  polymorphic types and RTTI.
- Full and partial specialisations customise class templates and compose; overload function
  templates instead of specialising them.
- Unqualified calls use ADL; the `using std::swap;` two-step gives you fallbacks plus ADL.
- Debug with gdb on `-g` builds: breakpoints, backtraces, printing dynamic types, watchpoints and
  core files.

## Further reading

- cppreference, "Derived classes" (virtual base classes): <https://en.cppreference.com/w/cpp/language/derived_class>
- cppreference, "dynamic_cast conversion": <https://en.cppreference.com/w/cpp/language/dynamic_cast>
- cppreference, "Partial template specialization": <https://en.cppreference.com/w/cpp/language/partial_specialization>
- cppreference, "Argument-dependent lookup": <https://en.cppreference.com/w/cpp/language/adl>
- C++ Core Guidelines, C.129 to C.153 (class hierarchies): <https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#S-hier>
- Debugging with GDB: <https://sourceware.org/gdb/current/onlinedocs/gdb.html/>
