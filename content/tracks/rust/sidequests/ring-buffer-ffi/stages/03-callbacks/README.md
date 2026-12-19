`cbuf_drain_lines(b, fn, ctx)` calls a C function pointer for every complete line. Let Rust
callers pass a closure:

```rust
pub fn drain_lines<F>(&mut self, f: F) -> usize
where
    F: FnMut(&[u8]) -> ControlFlow<()>,
```

- Each line comes without its `'\n'`; an incomplete last line stays in the buffer. Returning
  `ControlFlow::Break(())` stops after that line. The result is how many lines were given.
- A closure is not a C function pointer. Write a generic `unsafe extern "C" fn trampoline<F>`
  that C can call, and pass a pointer to your state (the closure) as `ctx`; the trampoline
  casts `ctx` back and calls it. Each `F` gets its own trampoline.
- The `line` pointer is valid only during the call: the C code overwrites it afterwards.
  The slice you build from it must not outlive the call (your signature already makes that so).
  `slice::from_raw_parts` needs a non-null pointer even for length 0.
- **A panic must not unwind through C**: in an `extern "C"` function it aborts the process.
  Catch it in the trampoline with `std::panic::catch_unwind`, stop the walk, and once the C
  function has returned, re-raise it with `resume_unwind`, so the caller sees the original
  panic and the buffer is still usable.
