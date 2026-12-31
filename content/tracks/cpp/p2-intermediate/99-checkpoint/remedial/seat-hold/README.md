# Seat Hold

Practice for *Checkpoint 2*. A theatre holds seats while a customer pays. When the customer walks
away, or an exception stops the sale, the seats must come back by themselves.

Write the members of `Theatre` and `Hold` in `theatre.cpp`, and the template `successes` in
`theatre.hpp`.

| Member | Does |
| --- | --- |
| `Theatre(seats)` | `std::invalid_argument` when `seats` is negative |
| `hold(count)` | A `Hold` on `count` seats, which stop being available at once; or `SeatError::BadCount` when `count < 1`, or `SeatError::SoldOut` when fewer than `count` are available |
| `available()`, `sold()` | Seats that nobody holds or bought; seats that were confirmed |
| `Hold::seats()` | How many seats it holds; 0 after `confirm` or after it was moved from |
| `Hold::confirm()` | The seats are sold. `std::logic_error` when the hold is empty |
| `~Hold()` | Makes the seats available again, unless they were confirmed or the hold was moved from |
| `Hold(Hold&&)`, `operator=(Hold&&)` | Hand the seats over; the assignment first gives back the seats that the target held |

`successes(results)` takes a `std::vector<std::expected<T, E>>` by value and returns the values
in order, without the errors. It must work with a move-only `T`, such as `Hold`, and accept only a
`std::movable` one.

```cpp
if (auto hold = theatre.hold(2)) {
    take_payment();    // when this throws, the 2 seats come back
    hold->confirm();
}
```

Tools: `std::expected`, `std::unexpected`, `std::exchange`, `std::move`, `*std::move(result)`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
