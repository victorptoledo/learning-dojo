# Mini Serde

serde's trick is a **data model** in the middle: types describe themselves with
`Serialize`, formats implement `Serializer` once, and every type then works with every format.
`src/lib.rs` gives you the traits of a small version of that model. You write three things.

## 1. `Serialize` for the standard types

Pick the shape for each:

| Type | Shape |
| --- | --- |
| `bool` | `serialize_bool` |
| `i8`, `i16`, `i32`, `i64` | `serialize_i64` |
| `u8`, `u16`, `u32`, `u64`, `usize` | `serialize_u64` |
| `f32`, `f64` | `serialize_f64` |
| `str`, `String` | `serialize_str` |
| `Option<T>` | `serialize_none`, or `serialize_some(value)` |
| `[T]`, `Vec<T>` | `serialize_seq(Some(len))`, one `serialize_element` per element, `end` |
| `&T` | whatever `T` does |

## 2. `to_json`: a JSON `Serializer`

Compact JSON, no spaces:

- `true`, `false`, `null` for `None`; integers in decimal.
- Floats with Rust's `{:?}` format (`1.0`, `0.5`, `1e100`). NaN and infinities are
  `Err(JsonError::NonFiniteFloat)`, wherever they are.
- Strings in double quotes. Escape `"` as `\"`, `\` as `\\`, newline `\n`, carriage return
  `\r`, tab `\t`, backspace `\b`, form feed `\f`, and every other character below U+0020 as
  `\u00XX` with lowercase hex. Everything else, `/` and non-ASCII included, is written as is.
- Sequences `[a,b]`; structs `{"key":value,...}` in field order; a unit variant is its name as a
  string (`"Pickup"`).

Hint: the serializer needs somewhere to write. A struct holding `&mut String` works, and the
sequence and struct states can hold the same reference.

## 3. `impl_serialize!`: what `#[derive(Serialize)]` generates

```rust
impl_serialize!(Point { x, y });                                  // fields in this order
impl_serialize!(Renamed { order_id as "orderId", unit_price });   // a field renamed in the output
impl_serialize!(enum Kind { Delivery, Pickup });                  // unit variants only
```

A struct calls `serialize_struct` with its name and its **number of fields**, then
`serialize_field` for each field (with the renamed key when there is one), then `end`. An enum
calls `serialize_unit_variant(type name, variant name)`. Trailing commas and empty structs are
allowed.

The hidden tests also use a second format that prints the shapes, so each impl must use the
right one, and a property test feeds 500 generated strings through `to_json` and reads them back.
There are 2 tests in `tests/visible.rs` and 10 hidden ones.
