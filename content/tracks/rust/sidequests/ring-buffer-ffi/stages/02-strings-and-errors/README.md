C reports errors as `int` codes and text as `char *`. Turn both into Rust values.

**A macro for C enums.** Write `ffi_enum!`, exported from the crate (`#[macro_export]`), that
turns

```rust
ffi_enum! {
    /// Doc comments and attributes are kept.
    pub enum Signal { Hup = 1, Int = 2, Kill = 9 }
}
```

into a `#[repr(i32)]` enum that derives `Debug, Clone, Copy, PartialEq, Eq, Hash`, with
`pub const ALL: &'static [Signal]` (in declaration order), `pub const fn code(self) -> c_int`,
and `impl TryFrom<c_int>` whose error is the unknown code. A trailing comma is optional.
Use `$crate`-free absolute paths (`::std::ffi::c_int`, `::core::convert::TryFrom`) so the macro
works in any crate. Then declare `CbufError` with it (`Empty = 1, Full = 2, Invalid = 3,
NoMem = 4`).

**Messages from C.** `impl Display for CbufError` with the library's own text,
`cbuf_strerror(code)`: a static string you must not free. Read it with `CStr::from_ptr`, and
implement `std::error::Error`.

**Owned strings from C.** `describe(&self) -> Result<String, CbufError>` calls `cbuf_describe`,
which allocates: copy it into a `String`, then free it with `cbuf_string_free`, never with
Rust's allocator. A null pointer is `Err(CbufError::NoMem)`. `live_strings() -> i64` exposes
the counter, and the tests call `describe` a thousand times and expect no string left alive.
