# Toll Booth

Practice for *Shapes*. `Vehicle` is a sealed interface with three records. Make the records refuse
impossible values, then write the methods of `Toll`.

## 1. Compact constructors

Each one throws `IllegalArgumentException` for:

| Record | Invalid when |
| --- | --- |
| `Motorbike(boolean electric)` | never |
| `Car(int people)` | `people` is not 1 to 9 |
| `Truck(int axles, double tonnes)` | `axles < 2` or `tonnes <= 0` |

## 2. `Toll`

`cents(vehicle)` is the price:

| Vehicle | Cents |
| --- | --- |
| electric motorbike | 0 |
| other motorbike | 100 |
| car with 3 people or more | 150 |
| other car | 250 |
| truck above 20 tonnes | 400 for each axle, plus 1000 |
| other truck | 400 for each axle |

`name(vehicle)` is `"motorbike"`, `"car"`, `"heavy truck"` (above 20 tonnes) or `"truck"`.

`total(vehicles)` is the sum of the prices of a list.

Use `switch` expressions with record patterns and `when` guards, and **no `default`**: when somebody adds
a new vehicle, the compiler then shows every place to change.

> Tip: `case Truck(int axles, double tonnes) when tonnes > 20 -> ...`, and `_` for a component
> that you do not need: `case Car(_) -> ...`. A guarded case comes before the case without a guard.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
