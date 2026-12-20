# Thermometer Modules

Practice for *Pantry Modules*. `src/lib.rs` has two conversions and a helper in one file.

1. Move them into `src/temperature.rs`, a module callers reach as `kata::temperature`.
2. Keep the short paths with `pub use`: `kata::to_fahrenheit` and `kata::to_celsius`.
3. `round_tenth` is only a helper: it must not be public any more.
4. In `src/temperature.rs`, add a `#[cfg(test)] mod tests` with at least one `#[test]` of your
   own.

`src/lib.rs` should end up with only `mod` and `pub use` lines. Save a file to run the checks.
Passing gives practice XP; it does not change the kata.
