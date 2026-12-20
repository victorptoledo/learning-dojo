//! Safe Rust bindings to the cbuf C library. See README.md.

mod ffi;

use std::ptr::NonNull;

/// What can go wrong in cbuf.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum CbufError {
    Empty = 1,
    Full = 2,
    Invalid = 3,
    NoMem = 4,
}

/// A byte ring buffer owned by the C library.
pub struct RingBuffer {
    raw: NonNull<ffi::Cbuf>,
}

impl RingBuffer {
    /// A buffer of 1 to 1,048,576 bytes.
    pub fn new(capacity: usize) -> Result<Self, CbufError> {
        todo!("cbuf_new({capacity})")
    }

    pub fn capacity(&self) -> usize {
        todo!("cbuf_capacity({:p})", self.raw)
    }

    pub fn len(&self) -> usize {
        todo!()
    }

    pub fn is_empty(&self) -> bool {
        todo!()
    }

    /// Copies as much of data as fits; how many bytes it copied (0 when full).
    pub fn push(&mut self, data: &[u8]) -> usize {
        todo!("push {} bytes", data.len())
    }

    /// Moves up to out.len() bytes, oldest first, into out; how many (0 when empty).
    pub fn pop(&mut self, out: &mut [u8]) -> usize {
        todo!("pop up to {} bytes", out.len())
    }
}

/// How many buffers are alive in the C library.
pub fn live_buffers() -> i64 {
    todo!()
}
