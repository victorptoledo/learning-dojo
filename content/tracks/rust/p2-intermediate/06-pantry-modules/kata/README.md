# Pantry Modules

`src/lib.rs` holds a small pantry inventory in one file. It works, but everything is public
and everything is in one place. Reorganise it and extend it:

## 1. Split it into modules

| Path callers use | Where the code lives |
| :--- | :--- |
| `kata::units::parse_grams`, `kata::units::UnitError` | `src/units.rs` |
| `kata::pantry::Pantry`, `kata::pantry::Item` | `src/pantry.rs` or `src/pantry/mod.rs` (and its own files, if you like) |

- `src/lib.rs` only declares the modules and re-exports the API, so these short paths keep
  working: `kata::parse_grams`, `kata::UnitError`, `kata::Pantry`, `kata::Item`.
- No function or type is defined in `lib.rs` any more.
- `Item::parse` reads its weight with `units::parse_grams`. The helper `split_fields` is not
  part of the public API any more: make it private or `pub(crate)`.

## 2. Add kilograms

`parse_grams` accepts grams only (`"500g"`). Make it also accept kilograms with up to three
decimals: `"2kg"` is 2000, `"1.5kg"` is 1500, `"0.125kg"` is 125. Spaces around the text and
between the number and the unit are allowed (`" 1.5 kg "`). These are errors:

| Input | Error |
| :--- | :--- |
| `""` or only spaces | `UnitError::Empty` |
| `"5lb"`, `"5"` | `UnitError::UnknownUnit` |
| `"-1g"`, `"abc g"`, `"1.5g"`, `"1.2345kg"`, `"1.kg"` | `UnitError::BadNumber` |

Grams must be a whole number. Use integer arithmetic, not `f64`, so `"0.1kg"` is exactly 100.

## 3. Test it where it lives

- `src/units.rs` has a `#[cfg(test)] mod tests` with at least two `#[test]` functions of
  your own.
- `parse_grams` has a doc comment with an example in a ```` ``` ```` block; `cargo test` runs
  it as a doc test, so it must pass.

The grading tests check the paths above, the behaviour, and that the tests are there.
