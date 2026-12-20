# What the 2021 Edition Lacks Next to 2024

The phases of this track use the 2024 edition. Most of what they teach compiles in a 2021 crate
too, because almost every feature comes with the compiler, not the edition. This lesson lists
the few things that do need 2024, and how to write them in 2021. It relies on the previous
lesson and on Smart Pointers (Advanced).

## Needs the 2024 edition

| 2024 feature | In a 2021 crate |
| --- | --- |
| `let` chains in `if` and `while` (Rust 1.88) | Nested `if let`, `match` on a tuple, or `let ... else` |
| `impl Trait` in return position captures every in-scope lifetime | Add `+ use<'a>` (Rust 1.82, every edition) or `+ 'a` |
| `if let` temporaries dropped before `else` | Bind the value first, or end the borrow before the `else` |
| Tail-expression temporaries dropped before locals | Store the value in a local before returning it |
| `Future` and `IntoFuture` in the prelude | `use std::future::Future;` |
| `Box<[T]>` iterates by value with `into_iter()` | `into_vec().into_iter()` |
| `gen` as a keyword | `gen` is still a valid identifier |

### Let chains

```rust
// 2024
if let Some((host, port)) = text.split_once(':')
    && let Ok(port) = port.parse::<u16>()
    && port > 0
{
    return Some((host, port));
}

// 2021: let-else (Rust 1.65) keeps it flat
let Some((host, port)) = text.split_once(':') else { return None };
let Ok(port) = port.parse::<u16>() else { return None };
if port == 0 {
    return None;
}
Some((host, port))
```

### Lifetime capture

```rust
fn evens(bytes: &[u8]) -> impl Iterator<Item = &u8> {
    bytes.iter().filter(|b| *b % 2 == 0)
}
```

The `&u8` in the item type names the lifetime, so this works in both editions. Without it,
2021 does not capture the input lifetime in the hidden type:

```rust
fn evens(bytes: &[u8]) -> impl Iterator<Item = u8> + '_ {   // 2021 needs + '_
    bytes.iter().copied().filter(|b| b % 2 == 0)
}
```

In 2024 the `+ '_` is not needed; `use<..>` says exactly what is captured in any edition.

### If let temporaries

```rust
let cache = RefCell::new(HashMap::new());
if let Some(value) = cache.borrow().get(&key) {
    use_it(*value);
} else {
    cache.borrow_mut().insert(key, 1);   // 2021: panics, the borrow() lives until here
}
```

In 2021 the `Ref` returned by `borrow()` lives until the end of the whole `if let`, `else`
included, so `borrow_mut()` panics with "already borrowed". In 2024 it is dropped before the
`else` runs. On 2021, copy the value out first:

```rust
let found = cache.borrow().get(&key).copied();
match found {
    Some(value) => use_it(value),
    None => { cache.borrow_mut().insert(key, 1); }
}
```

## Works in 2021 on a recent compiler

`let ... else` (1.65), `async fn` in traits (1.75), `LazyCell` and `LazyLock` (1.80),
`use<..>` bounds and `&raw const` (1.82), `unsafe extern` blocks and unsafe attributes such as
`#[unsafe(no_mangle)]` (1.82), and async closures (1.85). None of them needs the edition
change.

## Further reading

- [The Rust Edition Guide: Rust 2024](https://doc.rust-lang.org/edition-guide/rust-2024/index.html)
- [let chains in if and while](https://doc.rust-lang.org/edition-guide/rust-2024/let-chains.html)
- [if let temporary scope](https://doc.rust-lang.org/edition-guide/rust-2024/temporary-if-let-scope.html)
- [RPIT lifetime capture rules](https://doc.rust-lang.org/edition-guide/rust-2024/rpit-lifetime-capture.html)
