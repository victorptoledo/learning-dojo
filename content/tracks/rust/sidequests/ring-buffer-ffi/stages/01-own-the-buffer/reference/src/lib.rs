//! Safe Rust bindings to the cbuf C library. See README.md.

mod ffi;

use std::ffi::c_int;
use std::ptr::NonNull;

/// What can go wrong in cbuf.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum CbufError {
    Empty = 1,
    Full = 2,
    Invalid = 3,
    NoMem = 4,
}

impl CbufError {
    fn from_code(code: c_int) -> Self {
        match code {
            1 => Self::Empty,
            2 => Self::Full,
            4 => Self::NoMem,
            _ => Self::Invalid,
        }
    }
}

/// A byte ring buffer owned by the C library.
pub struct RingBuffer {
    raw: NonNull<ffi::Cbuf>,
}

impl RingBuffer {
    /// A buffer of 1 to 1,048,576 bytes.
    pub fn new(capacity: usize) -> Result<Self, CbufError> {
        let mut err: c_int = 0;
        // SAFETY: err is a valid place for the C function to write a status.
        let raw = unsafe { ffi::cbuf_new(capacity, &mut err) };
        NonNull::new(raw)
            .map(|raw| Self { raw })
            .ok_or_else(|| CbufError::from_code(err))
    }

    pub fn capacity(&self) -> usize {
        // SAFETY: self.raw is a live buffer until drop.
        unsafe { ffi::cbuf_capacity(self.raw.as_ptr()) }
    }

    pub fn len(&self) -> usize {
        // SAFETY: as above.
        unsafe { ffi::cbuf_len(self.raw.as_ptr()) }
    }

    pub fn is_empty(&self) -> bool {
        self.len() == 0
    }

    /// Copies as much of data as fits; how many bytes it copied (0 when full).
    pub fn push(&mut self, data: &[u8]) -> usize {
        let mut written = 0;
        // SAFETY: data is valid for data.len() bytes (an empty slice's pointer is non-null and
        // never read); written is a valid place.
        unsafe { ffi::cbuf_push(self.raw.as_ptr(), data.as_ptr(), data.len(), &mut written) };
        written
    }

    /// Moves up to out.len() bytes, oldest first, into out; how many (0 when empty).
    pub fn pop(&mut self, out: &mut [u8]) -> usize {
        let mut read = 0;
        // SAFETY: out is valid for writes of out.len() bytes.
        unsafe { ffi::cbuf_pop(self.raw.as_ptr(), out.as_mut_ptr(), out.len(), &mut read) };
        read
    }
}

impl Drop for RingBuffer {
    fn drop(&mut self) {
        // SAFETY: self.raw came from cbuf_new and is freed exactly once, here.
        unsafe { ffi::cbuf_free(self.raw.as_ptr()) };
    }
}

/// How many buffers are alive in the C library.
pub fn live_buffers() -> i64 {
    ffi::cbuf_live_buffers() as i64
}
