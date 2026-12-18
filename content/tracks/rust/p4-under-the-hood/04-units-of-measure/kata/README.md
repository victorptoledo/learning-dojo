# Units of Measure

NASA lost the Mars Climate Orbiter in 1999 because one program sent pound-force seconds to
another that expected newton seconds. In Rust a **newtype** makes that mistake a compile error:
`Meters(3.0) + Seconds(2.0)` does not compile, while `Meters(100.0) / Seconds(8.0)` is a
`MetersPerSecond`. Build that library with the traits and macros of this phase.

The types are given in `src/lib.rs`; the operators, iterators and macros are yours.

## 1. Operators on the three units

For `Meters`, `Seconds` and `MetersPerSecond`:

- `+` and `-` with the **same** unit, and unary `-`;
- `* f64` on either side (`Meters(2.0) * 3.0` and `0.5 * Seconds(8.0)`);
- `Sum`, so both `iter().sum()` (over references) and `into_iter().sum()` work, and an empty
  sum is zero;
- `Display` as the number, a space and the symbol: `3.5 m`, `2 s`, `12.5 m/s`. A precision is
  honoured: `format!("{:.2}", speed)` is `0.33 m/s`.

That is the same code three times: write a `macro_rules!` that generates it.

Between units: `Meters / Seconds = MetersPerSecond`, `MetersPerSecond * Seconds = Meters`, and
`Meters / Meters = f64` (a ratio has no unit).

## 2. Polyline

`Polyline` is a path through `Point`s (coordinates in `Meters`).

- `point.distance(other)` and `line.length()`, the sum of the segment lengths (0 for fewer than
  two points);
- `line[i]` with `Index<usize>` (it panics out of range, like a slice);
- `for point in &line`, `line.into_iter()` and `collect::<Polyline>()` from points;
- `line.segments()`: an iterator of `Meters`, the length of each segment in order, that knows its
  exact length (`ExactSizeIterator`, so `.len()` works).

## 3. Two macros

- `qty!(3 m)`, `qty!(2.5 s)`, `qty!(1.5 m/s)` and a leading minus (`qty!(-4 m)`) build the units
  from a literal.
- `polyline![(0, 0), (3, 4)]` builds a `Polyline` from pairs of numeric expressions (integers or
  floats, variables too), accepts a trailing comma, and `polyline![]` is empty.

Both are `#[macro_export]`, so the tests import them with `use kata::{qty, polyline}`: refer to the
crate's types through `$crate::`.

There are 2 tests in `tests/visible.rs` and 11 hidden ones.
