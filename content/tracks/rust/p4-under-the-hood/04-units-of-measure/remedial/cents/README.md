# Cents

Practice for *Units of Measure*. Money as a newtype, with operators and two macros, in
`src/lib.rs`.

1. `Cents(pub i64)` supports `+`, `-`, unary `-`, `+=`, `Cents * i64` and `i64 * Cents`, all
   giving `Cents`, and `Sum` over both `Cents` and `&Cents`.
2. `Display` writes a sign only when negative, the units, a dot and two digits:
   `Cents(1230)` → `12.30`, `Cents(-105)` → `-1.05`, `Cents(7)` → `0.07`.
3. `cents!(12, 30)` is `Cents(1230)` and `cents!(-1, 5)` is `Cents(-105)`: units, then cents.
4. `total![a, b, c]` adds any number of `Cents` expressions, a trailing comma allowed;
   `total![]` is `Cents(0)`. Write `$crate::Cents` in both macros.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
