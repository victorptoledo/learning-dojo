# Locker Key

Practice for *Resource Handles*. The files `lockers.hpp` and `lockers.cpp` are given and correct. They
hold two old interfaces that depend on the caller to clean up. Wrap both in `key.cpp`.

## Part 1: `Key`, a move-only handle

`lockers::take()` lends the number of a free locker and `lockers::give_back(number)` must be called
**exactly once** for it. `Key` owns one number, or nothing.

| Member | Does |
| --- | --- |
| `Key()` | Takes a locker |
| `~Key()` | Gives it back, when it still has one |
| `Key(Key&&) noexcept` | Takes the other key's number; the other becomes empty |
| `operator=(Key&&) noexcept` | Gives back its **own** number first, then takes the other's. `k = std::move(k)` keeps the number |
| `number()` | The number, or `Key::kNone` when empty |
| `release() noexcept` | Returns the number and becomes empty **without** giving it back: the caller must do it now |

Copies are deleted in the header: two owners would give the same number back twice.

## Part 2: `Lamp`, a `std::unique_ptr` with your deleter

`lamp_new(watts)` allocates a C object and `lamp_free` releases it; `delete` would be wrong. Write
`LampDeleter::operator()`, `make_lamp(watts)`, and `brighter(a, b)`, which receives two lamps **by value**
and returns the one with more watts (`a` on a tie); the other one is freed. A null lamp loses against
any lamp.

Tools: `std::exchange(number_, kNone)`, `std::move`, `lamp.get()`, `lamp_watts(...)`.

The tests run under AddressSanitizer and count the lockers and lamps in use.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
