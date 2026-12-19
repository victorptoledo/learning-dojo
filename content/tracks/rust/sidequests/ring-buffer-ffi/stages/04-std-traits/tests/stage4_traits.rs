//! Stage 4 contract: the standard traits, so the buffer works with the rest of Rust.

use std::io::{self, BufRead, BufReader, Read, Write};
use std::thread;

use cbuf::{CbufError, RingBuffer};

#[test]
fn write_and_read_like_any_stream() {
    let mut buffer = RingBuffer::new(32).unwrap();
    write!(buffer, "{}-{}", 12, 'a'.to_string() + "b").unwrap();
    buffer.flush().unwrap();
    let mut text = String::new();
    buffer.read_to_string(&mut text).unwrap();
    assert_eq!(text, "12-ab");
}

#[test]
fn write_all_reports_a_full_buffer() {
    let mut buffer = RingBuffer::new(4).unwrap();
    let error = buffer.write_all(b"too long").unwrap_err();
    assert_eq!(error.kind(), io::ErrorKind::WriteZero);
    assert_eq!(buffer.len(), 4);
}

#[test]
fn io_copy_and_buf_read_work() {
    let mut buffer = RingBuffer::new(64).unwrap();
    io::copy(&mut &b"alpha\nbeta\n"[..], &mut buffer).unwrap();
    let names: Vec<String> = BufReader::new(buffer).lines().map(Result::unwrap).collect();
    assert_eq!(names, ["alpha", "beta"]);
}

#[test]
fn extend_fills_until_full() {
    let mut buffer = RingBuffer::new(300).unwrap();
    buffer.extend((0..=255u8).cycle().take(1000));
    assert_eq!(buffer.len(), 300);
    let mut out = vec![0u8; 300];
    buffer.pop(&mut out);
    assert_eq!(out[0], 0);
    assert_eq!(out[256], 0);
    assert_eq!(out[299], 43);
}

#[test]
fn try_from_bytes_and_debug() {
    let buffer = RingBuffer::try_from(&b"xyz"[..]).unwrap();
    assert_eq!((buffer.len(), buffer.capacity()), (3, 3));
    assert_eq!(format!("{buffer:?}"), "cbuf len=3 cap=3");
    assert_eq!(
        RingBuffer::try_from(&b""[..]).err(),
        Some(CbufError::Invalid)
    );
}

#[test]
fn a_buffer_can_move_to_another_thread() {
    let mut buffer = RingBuffer::new(16).unwrap();
    buffer.push(b"from main");
    let handle = thread::spawn(move || {
        let mut text = String::new();
        let mut buffer = buffer;
        buffer.read_to_string(&mut text).unwrap();
        text
    });
    assert_eq!(handle.join().unwrap(), "from main");
}
