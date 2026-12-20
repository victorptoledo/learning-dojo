# What the 2024 Edition Changed

The 2024 edition came with Rust 1.85 (February 2025) and is the one this track teaches: every
kata's `Cargo.toml` says `edition = "2024"`. It is the largest edition so far. This lesson lists
its changes, groups them by how often you meet them, and points to the lessons that use them. It
relies on the Advanced phase (lifetimes and smart pointers).

## Changes you meet in everyday code

| Change | In short |
| --- | --- |
| Let chains in `if` and `while` (Rust 1.88) | `if let Some(x) = a && let Ok(y) = f(x) && y > 0 { }` |
| `if let` temporary scope | Temporaries of the condition are dropped before `else` |
| Tail-expression temporary scope | Temporaries of a block's last expression are dropped before its locals |
| RPIT lifetime capture | `-> impl Trait` captures every lifetime in scope; `use<..>` narrows it |
| Prelude | `Future` and `IntoFuture` need no `use` |
| `Box<[T]>` | `into_iter()` yields the items by value |

```rust
// The if let rule: this panicked in 2021 and works in 2024
if let Some(value) = cache.borrow().get(&key) {
    println!("{value}");
} else {
    cache.borrow_mut().insert(key, 1);
}
```

## Changes in unsafe code

| Change | 2024 form |
| --- | --- |
| Unsafe extern blocks | `unsafe extern "C" { safe fn abs(x: i32) -> i32; }` |
| Unsafe attributes | `#[unsafe(no_mangle)]`, `#[unsafe(export_name = "...")]` |
| `unsafe_op_in_unsafe_fn` warns | An `unsafe { }` block inside each `unsafe fn` |
| References to `static mut` are errors | An atomic, a `Mutex`, or `&raw const` / `&raw mut` |
| Newly unsafe functions | `std::env::set_var`, `std::env::remove_var` |

The Traits, Macros and Unsafe phase writes FFI this way; its lesson on unsafe code explains why
the body of an `unsafe fn` is no longer one big unsafe block.

## Smaller language changes

- **Never type fallback:** an expression of type `!` whose type is not otherwise fixed now
  falls back to `!` instead of `()`.
- **Match ergonomics reservations:** `mut`, `ref` and `&` cannot be written inside patterns
  that already bind by reference.
- **Macros:** the `expr` fragment also matches `const { }` blocks and `_` (`expr_2021` keeps the
  old meaning), and a missing fragment specifier is an error.
- **Reserved:** `gen` is a keyword, and `#"..."#` guarded strings are reserved syntax.

## Cargo, rustdoc and rustfmt

- **Resolver 3** is the default: Cargo prefers dependency versions whose `rust-version` your
  toolchain supports.
- **`Cargo.toml` keys:** only `dev-dependencies` and `build-dependencies`, not the underscore
  spellings.
- **Inherited `default-features`:** a member's `default-features = false` on a workspace
  dependency, which earlier editions ignored, takes effect (since Rust 1.99; 1.85 to 1.98
  rejected it).
- **Rustdoc** compiles all doctests of a crate together, which makes them much faster.
- **Rustfmt** formats with the 2024 style edition.

## Further reading

- [The Rust Edition Guide: Rust 2024](https://doc.rust-lang.org/edition-guide/rust-2024/index.html)
- [Announcing Rust 1.85.0 and Rust 2024](https://blog.rust-lang.org/2025/02/20/Rust-1.85.0/)
- [if let temporary scope](https://doc.rust-lang.org/edition-guide/rust-2024/temporary-if-let-scope.html)
