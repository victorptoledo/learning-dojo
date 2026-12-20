//! Stage 1 contract: a safe owner for the C buffer.

use std::sync::{Mutex, MutexGuard};

use cbuf::{CbufError, RingBuffer, live_buffers};

/// The C library counts live buffers for the whole process: tests that look at the count
/// run one at a time.
fn serial() -> MutexGuard<'static, ()> {
    static LOCK: Mutex<()> = Mutex::new(());
    LOCK.lock().unwrap_or_else(|poisoned| poisoned.into_inner())
}

#[test]
fn push_and_pop_in_order() {
    let _guard = serial();
    let mut buffer = RingBuffer::new(8).unwrap();
    assert_eq!(
        (buffer.capacity(), buffer.len(), buffer.is_empty()),
        (8, 0, true)
    );
    assert_eq!(buffer.push(b"hello"), 5);
    assert_eq!(buffer.len(), 5);
    let mut out = [0u8; 3];
    assert_eq!(buffer.pop(&mut out), 3);
    assert_eq!(&out, b"hel");
    assert_eq!(buffer.push(b" world"), 6); // wraps around the end
    assert_eq!(buffer.push(b"!"), 0); // full
    let mut rest = [0u8; 16];
    assert_eq!(buffer.pop(&mut rest), 8);
    assert_eq!(&rest[..8], b"lo world");
    assert_eq!(buffer.pop(&mut rest), 0);
    assert!(buffer.is_empty());
}

#[test]
fn partial_writes_report_what_fit() {
    let _guard = serial();
    let mut buffer = RingBuffer::new(4).unwrap();
    assert_eq!(buffer.push(b"abcdef"), 4);
    assert_eq!(buffer.push(b""), 0);
    let mut none: [u8; 0] = [];
    assert_eq!(buffer.pop(&mut none), 0);
    assert_eq!(buffer.len(), 4);
}

#[test]
fn bad_capacities_are_errors() {
    let _guard = serial();
    assert_eq!(RingBuffer::new(0).err(), Some(CbufError::Invalid));
    assert_eq!(RingBuffer::new(1_048_577).err(), Some(CbufError::Invalid));
    assert!(RingBuffer::new(1_048_576).is_ok());
}

#[test]
fn every_buffer_is_freed_exactly_once() {
    let _guard = serial();
    let before = live_buffers();
    {
        let a = RingBuffer::new(16).unwrap();
        let b = RingBuffer::new(32).unwrap();
        assert_eq!(live_buffers(), before + 2);
        let moved = a; // moving must not free
        assert_eq!(live_buffers(), before + 2);
        drop(b);
        assert_eq!(live_buffers(), before + 1);
        drop(moved);
    }
    assert_eq!(live_buffers(), before);
    let boxed: Vec<RingBuffer> = (1..=10).map(|n| RingBuffer::new(n).unwrap()).collect();
    assert_eq!(live_buffers(), before + 10);
    drop(boxed);
    assert_eq!(live_buffers(), before);
}
