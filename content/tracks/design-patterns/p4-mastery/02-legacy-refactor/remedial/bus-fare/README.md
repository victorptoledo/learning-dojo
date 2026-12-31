# The Bus Fare

Practice for *Tame the God Class*. `LegacyFare.calc(3, true, 2, false)`: what is a `3`? The method has a type code, two flags and `if`s inside `if`s. Nobody knows all of its rules, but it is right, because the buses use it. Do not guess: **read it, and compare with it**.

Write the same rules in a way that people can read:

- **`enum Passenger`** with `ADULT`, `CHILD`, `STUDENT`, `SENIOR` (the codes 1 to 4, in this order). It owns what is different between them: `long discount(long cents)` gives the price for this kind of person.
- **`record Ride(Passenger passenger, int zones, boolean night, boolean card)`** instead of four loose values. A number of zones below 1 throws `IllegalArgumentException`.
- **`Fare.of(Ride ride)`** gives the price in cents: exactly the number of `LegacyFare.calc(code, night, zones, card)`.

The rules for the shape: `Fare` and `Ride` have no `switch` and never ask **which** passenger it is. Every number that has a meaning has a name (`static final`).

> A good order: write a test that compares old and new for every passenger, 1 to 12 zones and both flags. Then move one rule at a time, and let the test tell you when you are wrong. Look twice at the order of the discounts and at the rounding.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
