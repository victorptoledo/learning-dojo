# Sidequest: Safe bindings to a C ring buffer

Most of the world's libraries are written in C: SQLite, zlib, libgit2, OpenSSL. Rust uses
them through FFI, and the job of a **binding crate** is to put a safe API in front of the
unsafe calls, so that no caller can leak, double-free or read freed memory, whatever they do.

`csrc/cbuf.c` is a small C library: a byte ring buffer with a callback API. It is given, it
is compiled by the given `build.rs` with the system's C compiler, and you never change it.
Read `csrc/cbuf.h`: it is the contract your `unsafe` blocks rely on.

```rust
let mut buffer = RingBuffer::new(64)?;
write!(buffer, "GET / HTTP/1.1\nHost: dojo\n")?;
buffer.drain_lines(|line| {
    println!("{}", String::from_utf8_lossy(line));
    ControlFlow::Continue(())
});
```

Four stages: ownership, strings and status codes, callbacks, and the standard traits.

- `cargo test` runs your tests and the dojo's; `cargo fmt --check` and `cargo clippy` are
  checked too. No crates from crates.io: the binding is yours, not `bindgen`'s.
- Keep every `unsafe` block small and write a `// SAFETY:` comment saying why the header's
  rules hold there. The library counts live buffers and strings, and the tests use the counts
  to catch leaks and double frees.

When you are done, `[A]` copies a review prompt: ask an AI about your design.
