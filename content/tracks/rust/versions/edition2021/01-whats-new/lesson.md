# What the 2021 Edition Changed

Rust ships a new compiler every six weeks, and old code keeps compiling. A few changes would
break old code, so Rust groups them into an **edition**, chosen per crate in `Cargo.toml`:

```toml
[package]
edition = "2021"
```

Editions are 2015, 2018, 2021 and 2024. Crates of different editions link together, so a 2021
crate can depend on a 2024 one. And most new features are not tied to an edition at all: a 2021
crate on a recent compiler has `async fn` in traits (Rust 1.75), `LazyLock` (1.80) and async
closures (1.85). Only the changes listed in the edition guide need the newer edition.

The 2021 edition came with Rust 1.56 (October 2021). The phases of this track use the 2024
edition; this lesson is about code still on 2021. It relies on the Intermediate phase (traits,
iterators and closures).

## The changes of 2021

| Change | What it means |
| --- | --- |
| Additions to the prelude | `TryFrom`, `TryInto` and `FromIterator` need no `use` |
| Default Cargo feature resolver | `resolver = "2"`: features of dev, build and target-specific dependencies no longer leak into normal builds |
| `IntoIterator` for arrays | `array.into_iter()` yields values, not references |
| Disjoint capture in closures | A closure captures only the fields it uses |
| Panic macro consistency | `panic!` with one argument is always a format string |
| Reserved syntax | `ident#`, `ident"..."` and `ident'...'` are reserved for future literals |
| Warnings promoted to errors | Trait objects need `dyn`; `...` range patterns are errors |
| Or patterns in `macro_rules` | `$x:pat` also matches `A \| B` |

The edition guide also lists raw lifetimes (`'r#a`) and C-string literals (`c"text"`), which
later compilers added to the 2021 edition because the reserved syntax made room for them.

## Arrays and into_iter

```rust
let names = [String::from("a"), String::from("b")];
for name in names.into_iter() {
    // 2018: name is &String (into_iter resolved to the slice method)
    // 2021: name is String, moved out of the array
}
```

## Disjoint captures

```rust
let mut point = Point { x: 1, y: 2 };
let mut bump_x = || point.x += 1;
let y = &point.y;   // 2018: error, the closure borrowed all of `point`
bump_x();           // 2021: fine, it borrowed only `point.x`
```

The change can move the moment a captured value is dropped, which is why `cargo fix --edition`
sometimes adds `let _ = &value;` inside a closure: it keeps the old drop order.

## Panic and dyn

```rust
panic!("{}");          // 2021: error, "{}" is a format string with no argument
panic!("{}", "{}");    // what 2018 code meant

fn draw(shape: &Shape) {}       // 2021: error, write &dyn Shape
fn draw(shape: &dyn Shape) {}
```

## Further reading

- [The Rust Edition Guide: Rust 2021](https://doc.rust-lang.org/edition-guide/rust-2021/index.html)
- [What are editions?](https://doc.rust-lang.org/edition-guide/editions/index.html)
- [Cargo: feature resolver version 2](https://doc.rust-lang.org/cargo/reference/resolver.html#feature-resolver-version-2)
