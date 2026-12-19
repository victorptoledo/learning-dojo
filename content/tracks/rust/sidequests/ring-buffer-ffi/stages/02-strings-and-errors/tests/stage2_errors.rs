//! Stage 2 contract: C strings, and status codes as a Rust enum made by a macro.

use std::error::Error;
use std::sync::{Mutex, MutexGuard};

use cbuf::{CbufError, RingBuffer, ffi_enum, live_strings};

fn serial() -> MutexGuard<'static, ()> {
    static LOCK: Mutex<()> = Mutex::new(());
    LOCK.lock().unwrap_or_else(|poisoned| poisoned.into_inner())
}

ffi_enum! {
    /// A test of the macro with other codes, attributes and no trailing comma.
    pub enum Signal {
        Hup = 1,
        /// Interrupt.
        Int = 2,
        Kill = 9
    }
}

#[test]
fn the_macro_builds_a_c_enum() {
    assert_eq!(Signal::ALL, &[Signal::Hup, Signal::Int, Signal::Kill]);
    assert_eq!(Signal::Kill.code(), 9);
    assert_eq!(Signal::try_from(2), Ok(Signal::Int));
    assert_eq!(Signal::try_from(3), Err(3));
    assert_eq!(std::mem::size_of::<Signal>(), 4);
    let set: std::collections::HashSet<Signal> = Signal::ALL.iter().copied().collect();
    assert_eq!(set.len(), 3);
    assert_eq!(format!("{:?}", Signal::Hup), "Hup");
}

#[test]
fn cbuf_errors_use_the_macro_and_the_c_messages() {
    assert_eq!(
        CbufError::ALL,
        &[
            CbufError::Empty,
            CbufError::Full,
            CbufError::Invalid,
            CbufError::NoMem
        ]
    );
    assert_eq!(CbufError::Full.code(), 2);
    assert_eq!(CbufError::try_from(4), Ok(CbufError::NoMem));
    assert_eq!(CbufError::try_from(0), Err(0));
    assert_eq!(CbufError::Empty.to_string(), "the buffer is empty");
    assert_eq!(CbufError::Invalid.to_string(), "invalid argument");
    let boxed: Box<dyn Error> = Box::new(CbufError::NoMem);
    assert_eq!(boxed.to_string(), "out of memory");
}

#[test]
fn describe_copies_and_frees_the_c_string() {
    let _guard = serial();
    let before = live_strings();
    let mut buffer = RingBuffer::new(8).unwrap();
    buffer.push(b"abc");
    assert_eq!(buffer.describe(), Ok("cbuf len=3 cap=8".to_string()));
    for _ in 0..1000 {
        buffer.describe().unwrap();
    }
    assert_eq!(
        live_strings(),
        before,
        "every string from cbuf_describe must be freed"
    );
}
