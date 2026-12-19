//! The raw declarations of csrc/cbuf.h. Nothing here is safe to call without reading the header.

/// The C struct is opaque: Rust only ever holds a pointer to it.
#[repr(C)]
pub struct Cbuf {
    _private: [u8; 0],
}

// Declare the functions of csrc/cbuf.h that you need here, in an `unsafe extern "C"` block,
// with the Rust types that match the C ones (size_t is usize, int is c_int...).
