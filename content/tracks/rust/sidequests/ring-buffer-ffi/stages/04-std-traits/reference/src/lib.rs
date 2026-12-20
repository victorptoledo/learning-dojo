//! Safe Rust bindings to the cbuf C library. See README.md.

mod ffi;

use std::ffi::CStr;
use std::ffi::c_int;
use std::ffi::c_void;
use std::fmt;
use std::io;
use std::ops::ControlFlow;
use std::panic::{self, AssertUnwindSafe};
use std::ptr::NonNull;

/// Declares a fieldless enum for C status codes: `#[repr(i32)]`, `code()`, `ALL`, and
/// `TryFrom<c_int>` that gives back the unknown code as the error.
#[macro_export]
macro_rules! ffi_enum {
    (
        $(#[$meta:meta])*
        $vis:vis enum $name:ident {
            $($(#[$vmeta:meta])* $variant:ident = $value:expr),+ $(,)?
        }
    ) => {
        $(#[$meta])*
        #[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
        #[repr(i32)]
        $vis enum $name {
            $($(#[$vmeta])* $variant = $value),+
        }

        impl $name {
            /// Every variant, in declaration order.
            pub const ALL: &'static [$name] = &[$($name::$variant),+];

            /// The C value of this variant.
            pub const fn code(self) -> ::std::ffi::c_int {
                self as ::std::ffi::c_int
            }
        }

        impl ::core::convert::TryFrom<::std::ffi::c_int> for $name {
            type Error = ::std::ffi::c_int;

            fn try_from(code: ::std::ffi::c_int) -> ::core::result::Result<Self, Self::Error> {
                $(if code == $value { return ::core::result::Result::Ok($name::$variant); })+
                ::core::result::Result::Err(code)
            }
        }
    };
}

ffi_enum! {
    /// What can go wrong in cbuf.
    pub enum CbufError {
        Empty = 1,
        Full = 2,
        Invalid = 3,
        NoMem = 4,
    }
}

impl CbufError {
    fn from_code(code: c_int) -> Self {
        Self::try_from(code).unwrap_or(Self::Invalid)
    }
}

impl fmt::Display for CbufError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        // SAFETY: cbuf_strerror returns a static, NUL-terminated string for any code.
        let message = unsafe { CStr::from_ptr(ffi::cbuf_strerror(self.code())) };
        f.write_str(&message.to_string_lossy())
    }
}

impl std::error::Error for CbufError {}

/// A byte ring buffer owned by the C library.
pub struct RingBuffer {
    raw: NonNull<ffi::Cbuf>,
}

// SAFETY: the C library keeps no per-thread state and the buffer is only reached through
// &mut self or &self methods that only read; its counters are atomic. RingBuffer is not Sync
// because the NonNull field already opts out of it.
unsafe impl Send for RingBuffer {}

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

    /// The library's own description, such as "cbuf len=3 cap=8".
    pub fn describe(&self) -> Result<String, CbufError> {
        // SAFETY: self.raw is live; the result is NULL or a string we must free.
        let raw = unsafe { ffi::cbuf_describe(self.raw.as_ptr()) };
        if raw.is_null() {
            return Err(CbufError::NoMem);
        }
        // SAFETY: raw is a NUL-terminated string from cbuf_describe, freed right after the copy.
        let text = unsafe { CStr::from_ptr(raw) }
            .to_string_lossy()
            .into_owned();
        // SAFETY: raw came from cbuf_describe and is freed exactly once.
        unsafe { ffi::cbuf_string_free(raw) };
        Ok(text)
    }

    /// Calls f for every complete line at the front of the buffer, without its '\n', until it
    /// returns Break. Returns how many lines it was given. A panic in f stops the walk and
    /// carries on after the C code has returned.
    pub fn drain_lines<F>(&mut self, f: F) -> usize
    where
        F: FnMut(&[u8]) -> ControlFlow<()>,
    {
        struct State<F> {
            f: F,
            panic: Option<Box<dyn std::any::Any + Send>>,
        }

        unsafe extern "C" fn trampoline<F>(line: *const u8, len: usize, ctx: *mut c_void) -> c_int
        where
            F: FnMut(&[u8]) -> ControlFlow<()>,
        {
            // SAFETY: ctx is the &mut State<F> that drain_lines passed, alive for the call.
            let state = unsafe { &mut *ctx.cast::<State<F>>() };
            // SAFETY: the library gives a pointer valid for len bytes during this call.
            let line = if len == 0 {
                &[][..]
            } else {
                unsafe { std::slice::from_raw_parts(line, len) }
            };
            match panic::catch_unwind(AssertUnwindSafe(|| (state.f)(line))) {
                Ok(ControlFlow::Continue(())) => 0,
                Ok(ControlFlow::Break(())) => 1,
                Err(payload) => {
                    state.panic = Some(payload);
                    1
                }
            }
        }

        let mut state = State { f, panic: None };
        // SAFETY: the trampoline matches LineFn, and state outlives the call.
        let calls = unsafe {
            ffi::cbuf_drain_lines(
                self.raw.as_ptr(),
                trampoline::<F>,
                (&raw mut state).cast::<c_void>(),
            )
        };
        if let Some(payload) = state.panic {
            panic::resume_unwind(payload);
        }
        calls
    }
}

impl Drop for RingBuffer {
    fn drop(&mut self) {
        // SAFETY: self.raw came from cbuf_new and is freed exactly once, here.
        unsafe { ffi::cbuf_free(self.raw.as_ptr()) };
    }
}

impl fmt::Debug for RingBuffer {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self.describe() {
            Ok(text) => f.write_str(&text),
            Err(_) => f.write_str("cbuf"),
        }
    }
}

impl io::Write for RingBuffer {
    fn write(&mut self, buf: &[u8]) -> io::Result<usize> {
        Ok(self.push(buf))
    }

    fn flush(&mut self) -> io::Result<()> {
        Ok(())
    }
}

impl io::Read for RingBuffer {
    fn read(&mut self, buf: &mut [u8]) -> io::Result<usize> {
        Ok(self.pop(buf))
    }
}

impl Extend<u8> for RingBuffer {
    /// Pushes the bytes until the buffer is full; the rest are dropped.
    fn extend<I: IntoIterator<Item = u8>>(&mut self, iter: I) {
        let mut chunk = [0u8; 256];
        let mut n = 0;
        for byte in iter {
            if self.len() + n == self.capacity() {
                break;
            }
            chunk[n] = byte;
            n += 1;
            if n == chunk.len() {
                self.push(&chunk);
                n = 0;
            }
        }
        self.push(&chunk[..n]);
    }
}

impl TryFrom<&[u8]> for RingBuffer {
    type Error = CbufError;

    /// A buffer exactly as large as the bytes, holding them.
    fn try_from(bytes: &[u8]) -> Result<Self, CbufError> {
        let mut buffer = RingBuffer::new(bytes.len())?;
        buffer.push(bytes);
        Ok(buffer)
    }
}

/// How many buffers are alive in the C library.
pub fn live_buffers() -> i64 {
    ffi::cbuf_live_buffers() as i64
}

/// How many strings from cbuf_describe are not freed yet.
pub fn live_strings() -> i64 {
    ffi::cbuf_live_strings() as i64
}
