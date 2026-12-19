Declare the C functions and wrap them in `RingBuffer`.

1. In `src/ffi.rs`, declare in an `unsafe extern "C"` block the functions of `cbuf.h` you need:
   `cbuf_new`, `cbuf_free`, `cbuf_capacity`, `cbuf_len`, `cbuf_push`, `cbuf_pop` and
   `cbuf_live_buffers`. `size_t` is `usize`, `int` is `std::ffi::c_int`, `long` is `c_long`,
   `const uint8_t *` is `*const u8`, and `cbuf *` is `*mut Cbuf` (the opaque struct is given).
   A function that is safe for any argument, like `cbuf_live_buffers()`, can be declared
   `pub safe fn` so callers need no `unsafe`.
2. In `src/lib.rs`:

| Method | Does |
| --- | --- |
| `RingBuffer::new(capacity)` | `cbuf_new`; a null pointer becomes `Err(CbufError)` from the code it wrote to `err` |
| `capacity()`, `len()`, `is_empty()` | read the buffer |
| `push(&mut self, data: &[u8]) -> usize` | copies what fits, returns how many bytes |
| `pop(&mut self, out: &mut [u8]) -> usize` | moves up to `out.len()` bytes, oldest first |
| `Drop` | `cbuf_free`, exactly once |
| `live_buffers() -> i64` | the C counter, for the tests |

`RingBuffer` holds a `NonNull<ffi::Cbuf>`: it is never null, and it is not `Copy` or
`Clone`, so a buffer has one owner and is freed once when that owner drops. A full buffer
and an empty one are not errors for `push` and `pop`: they return 0.
