# Query String

Practice for *Mini Serde*. A trait, its impls and a macro that writes what a derive would, in
`src/lib.rs`, for query strings such as `q=async%20rust&page=2`.

1. `QueryValue` for `bool`, `i64`, `u32`, `str`, `String`, `&T` and `Option<T>`: the value as
   text, and `None` for an `Option` that is `None` (the parameter is left out).
2. `encode(text)` percent-encodes each UTF-8 byte as `%XX` in upper-case hex, except letters,
   digits, `-`, `.`, `_` and `~`: `"café"` → `"caf%C3%A9"`.
3. `impl_to_query!(Search { term as "q", page })` implements `ToQuery` for the struct: the
   fields in order, as `name=value` joined by `&`, name and value encoded, the name being the
   rename after `as` or else the field's own name. A trailing comma is allowed. Refer to
   everything from the macro with `$crate::`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
