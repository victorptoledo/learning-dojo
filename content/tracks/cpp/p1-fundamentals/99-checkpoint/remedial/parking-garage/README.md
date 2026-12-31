# Parking Garage

Practice for *Checkpoint 1*. Write `clean_plate` and the members of `Garage` declared in
`garage.hpp`, in `garage.cpp`. Times are whole minutes since the garage opened; prices are cents.

| Function or member | Does |
| --- | --- |
| `clean_plate(text)` | The plate in upper case without spaces and dashes: `"ab-12 cd"` → `"AB12CD"`. `std::nullopt` when another character appears, or when it does not have 2 to 8 letters and digits |
| `Garage(capacity)` | An empty garage. A negative capacity counts as 0 |
| `enter(plate, minute)` | Lets a car in. `false`, and nothing changes, for a bad plate, a car that is already inside, a full garage or a negative minute |
| `leave(plate, minute)` | Lets the car out and returns the price: **50 cents for each half hour that has started**. `std::nullopt`, and nothing changes, for a bad plate, a car that is not inside or a minute before it entered |
| `contains(plate) const` | Whether the car is inside |
| `free_places() const` | How many more cars fit |
| `plates() const` | The clean plates inside, in alphabetical order |

Every member that takes a plate cleans it first, so `"ab-12"` and `"AB 12"` are the same car.

```cpp
dojo::Garage garage(2);
garage.enter("ab-12", 0);    // true
garage.enter("AB12", 5);     // false: it is already inside
garage.leave("AB 12", 30);   // 50   (0 minutes cost 0, 1 to 30 cost 50, 31 cost 100)
```

Tools: `std::map` (a plate → the minute it entered), `find` and `erase(iterator)`, `std::isalnum`
and `std::toupper` (cast to `unsigned char` first), `std::optional`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
