# Move a Crate to 2024

`src/lib.rs` is a small 2021-edition crate:

- `Lengths` caches the length of words in a `RefCell<HashMap>`. `lookup(word)` returns the cached
  length, or computes it, stores it and returns it. It **panics** with "already borrowed" when the
  word is not cached yet.
- `c_abs(x)` calls `abs` from the C library through an `extern "C"` block.
- `dojo_double(x)` is exported to C under its own name with `#[no_mangle]`.

Move the crate to the **2024 edition**:

1. Set `edition = "2024"` in `Cargo.toml`. (The grading checks it.)
2. Build and fix what the 2024 edition rejects. Keep each function's behaviour:
   `c_abs(-7)` is 7 and `dojo_double(21)` is 42.
3. `lookup` must work for new and cached words. Under 2024 the `Ref` taken in the `if let`
   condition is dropped before the `else` block, so you should not need to restructure it.

> Tip: on your machine, `cargo fix --edition` does much of this before you change the edition.
> Read what it changed.
