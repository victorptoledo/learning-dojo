# Type Mechanics

Three small headers, one per mechanism from the lesson. Each starter compiles; the tests fail
until you fill in the parts marked **Yours**.

## 1. `devices.hpp`: multiple inheritance and RTTI

The hierarchy is given: `Sensor` and `Actuator` inherit **virtually** from `Device`, and
`Thermostat` inherits from both, so it has one `Device` part. Write:

- `sensors(devices)` and `actuators(devices)`: every device that **is** a `Sensor` (or an
  `Actuator`), Thermostats included, in order. Use `dynamic_cast`.
- `as_actuator(sensor)`: the `Actuator` side of the same object, or `nullptr`. This is a
  **cross-cast** between sibling bases, which only `dynamic_cast` can do.
- `kind(device)`: the **exact** dynamic type with `typeid`: `"device"`, `"sensor"`, `"actuator"`,
  `"thermostat"`, and `"unknown"` for any other class (a class derived from `Sensor` is
  `"unknown"`, although `dynamic_cast<Sensor*>` accepts it).

## 2. `describe.hpp`: template specialisation

`describe<T>()` returns `Describe<T>::name()`. The primary template says `"value"`. Add:

| Type | Name | Kind of specialisation |
| --- | --- | --- |
| `int`, `bool`, `double`, `std::string` | `int`, `bool`, `double`, `string` | full |
| `T*` | `pointer to <T>` | partial |
| `const T` | `const <T>` | partial |
| `std::vector<T>` | `vector of <T>` | partial |
| `std::map<K, V>` | `map from <K> to <V>` | partial |

They compose: `std::map<std::string, std::vector<bool*>>` is
`map from string to vector of pointer to bool`, and `int* const` is `const pointer to int`.

## 3. `text.hpp`: argument-dependent lookup

`text_of(x)` must call `to_text(x)` so that:

- the fallbacks in `dojo::fallback` work: `int` (`42`), `bool` (`true`), `std::string` (in double
  quotes), `std::vector<T>` (`[a, b]`, each element through `text_of`), `std::optional<T>`
  (`none` or the value's text), and `?` for unknown types;
- a type in **another namespace** that declares its own `to_text` next to it, such as
  `shop::Money`, uses that one, even inside a vector or an optional.

The starter's qualified call `fallback::to_text(value)` turns ADL off. The fix is the pattern
the standard library uses for `swap`.

There are 3 tests in `tests/visible_test.cpp` and 10 hidden ones, built with the address and
undefined behaviour sanitizers.
