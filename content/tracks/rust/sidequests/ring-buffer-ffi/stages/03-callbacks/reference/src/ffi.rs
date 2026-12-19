//! The raw declarations of csrc/cbuf.h. Nothing here is safe to call without reading the header.

use std::ffi::c_char;
use std::ffi::c_int;
use std::ffi::c_void;

/// The C struct is opaque: Rust only ever holds a pointer to it.
#[repr(C)]
pub struct Cbuf {
    _private: [u8; 0],
}

pub type LineFn = unsafe extern "C" fn(line: *const u8, len: usize, ctx: *mut c_void) -> c_int;

unsafe extern "C" {
    pub fn cbuf_new(capacity: usize, err: *mut c_int) -> *mut Cbuf;
    pub fn cbuf_free(b: *mut Cbuf);
    pub fn cbuf_capacity(b: *const Cbuf) -> usize;
    pub fn cbuf_len(b: *const Cbuf) -> usize;
    pub fn cbuf_push(b: *mut Cbuf, data: *const u8, len: usize, written: *mut usize) -> c_int;
    pub fn cbuf_pop(b: *mut Cbuf, out: *mut u8, cap: usize, read: *mut usize) -> c_int;
    pub safe fn cbuf_live_buffers() -> std::ffi::c_long;
    pub fn cbuf_describe(b: *const Cbuf) -> *mut c_char;
    pub fn cbuf_string_free(s: *mut c_char);
    pub safe fn cbuf_strerror(code: c_int) -> *const c_char;
    pub safe fn cbuf_live_strings() -> std::ffi::c_long;
    pub fn cbuf_drain_lines(b: *mut Cbuf, f: LineFn, ctx: *mut c_void) -> usize;
}
