# Moving a Crate from 2021 to 2024

The 2024 edition came with Rust 1.85 (February 2025). Moving a crate is mostly automatic:
`cargo fix --edition` rewrites what can be rewritten without changing meaning, and the compiler
points at the rest. This lesson is the order of the steps and the changes that need you. It
relies on the previous lessons and on Unsafe Rust and FFI (Traits, Macros and Unsafe).

## The steps

1. **Update the toolchain** to 1.85 or later (`rustup update`), and run the tests on the 2021
   edition first, so failures later are the edition's, not the compiler's.
2. **Run `cargo fix --edition --all-targets`** while the crate is still on 2021. It applies the
   migration lints: it adds `unsafe` to `extern` blocks, wraps unsafe operations, rewrites some
   `if let` as `match` to keep the old drop order, adds `use<..>` where a return type would now
   capture too much, and renames identifiers that became keywords (`gen` to `r#gen`).
3. **Set `edition = "2024"`** in `Cargo.toml`.
4. **Build, test and run clippy**, and fix what remains by hand (below).
5. **Format** with `cargo fmt`: rustfmt follows the edition's style edition unless
   `style_edition` says otherwise, so expect a formatting-only diff; commit it on its own.

In a workspace, every crate has its own edition, and crates of different editions link
together, so move one crate per change.

## What needs a decision

| Change | Error in 2024 | What to do |
| --- | --- | --- |
| Unsafe extern blocks | `extern "C" { ... }` | `unsafe extern "C" { ... }`; mark items that are safe to call with `safe fn` |
| Unsafe attributes | `#[no_mangle]`, `#[export_name]`, `#[link_section]` | `#[unsafe(no_mangle)]`, with a comment on why the name is unique |
| Newly unsafe functions | `std::env::set_var`, `remove_var` | Call them in `unsafe` only before other threads start, or pass configuration explicitly |
| `static mut` references | `&COUNTER` on a `static mut` (lint `static_mut_refs`) | An atomic, a `Mutex`, or `&raw const` if you need the pointer |
| `unsafe_op_in_unsafe_fn` | A warning | Put an `unsafe { }` block, with its `SAFETY` comment, inside each `unsafe fn` |
| Never type fallback | Code that relied on `!` becoming `()` | Annotate the type |
| `Cargo.toml` key names | `dev_dependencies`, `build_dependencies` | `dev-dependencies`, `build-dependencies` |

The dependency resolver also changes: the 2024 default is `resolver = "3"`, which prefers
versions whose `rust-version` your toolchain supports.

## Drop order

Two changes drop temporaries earlier. `cargo fix` keeps the old behaviour where the difference
could matter, so read what it changed:

- **`if let`:** the temporaries of the scrutinee are dropped before the `else` block. Code that
  took a `RefCell` borrow or a `Mutex` guard in the condition and needed it in `else` now works,
  and a lock is held for a shorter time.
- **Tail expressions:** temporaries in the last expression of a block are dropped before the
  block's locals. A function returning `cell.borrow().len()` with `cell` a local now compiles.

## Further reading

- [Transitioning an existing project to a new edition](https://doc.rust-lang.org/edition-guide/editions/transitioning-an-existing-project-to-a-new-edition.html)
- [The Rust Edition Guide: Rust 2024](https://doc.rust-lang.org/edition-guide/rust-2024/index.html)
- [Newly unsafe functions](https://doc.rust-lang.org/edition-guide/rust-2024/newly-unsafe-functions.html)
- [Disallow references to static mut](https://doc.rust-lang.org/edition-guide/rust-2024/static-mut-references.html)
