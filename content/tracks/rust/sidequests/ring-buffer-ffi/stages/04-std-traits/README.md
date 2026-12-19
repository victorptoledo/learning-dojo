Make `RingBuffer` work with the rest of Rust:

| Trait | Meaning |
| --- | --- |
| `io::Write` | `write` pushes what fits and returns how many bytes; `Ok(0)` when full, so `write_all` reports `ErrorKind::WriteZero` by itself |
| `io::Read` | `read` pops; `Ok(0)` when empty, which is end of stream |
| `Extend<u8>` | pushes bytes until the buffer is full and ignores the rest, without one C call per byte |
| `TryFrom<&[u8]>` | a buffer exactly as large as the bytes, holding them; empty bytes are `CbufError::Invalid` |
| `Debug` | the C description, `cbuf len=3 cap=3` |
| `Send` | a buffer can move to another thread |

With `Read` and `Write`, `write!`, `io::copy`, `read_to_string` and `BufReader::lines` work
for free. `Send` is the one `unsafe impl`: a raw pointer is neither `Send` nor `Sync`, so the
compiler cannot know it is fine. Write the `// SAFETY:` comment: the C library has no
thread-local state, and its counters are atomic. Do not implement `Sync`: two threads
reading `len` while a third pushes would race inside C.
