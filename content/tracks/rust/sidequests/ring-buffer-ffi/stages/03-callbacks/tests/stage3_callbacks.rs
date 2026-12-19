//! Stage 3 contract: a Rust closure called from C.

use std::ops::ControlFlow;
use std::panic::{self, AssertUnwindSafe};

use cbuf::RingBuffer;

fn lines(buffer: &mut RingBuffer) -> Vec<String> {
    let mut out = Vec::new();
    buffer.drain_lines(|line| {
        out.push(String::from_utf8_lossy(line).into_owned());
        ControlFlow::Continue(())
    });
    out
}

#[test]
fn complete_lines_go_to_the_closure() {
    let mut buffer = RingBuffer::new(64).unwrap();
    buffer.push(b"GET /\n\nHost: a\npartial");
    assert_eq!(lines(&mut buffer), ["GET /", "", "Host: a"]);
    assert_eq!(buffer.len(), 7); // "partial" waits for its '\n'
    buffer.push(b" line\n");
    assert_eq!(lines(&mut buffer), ["partial line"]);
    assert!(buffer.is_empty());
    assert_eq!(buffer.drain_lines(|_| ControlFlow::Continue(())), 0);
}

#[test]
fn lines_that_wrap_around_the_end_are_whole() {
    let mut buffer = RingBuffer::new(8).unwrap();
    buffer.push(b"abcde\n");
    assert_eq!(lines(&mut buffer), ["abcde"]);
    buffer.push(b"fghi\njk"); // written across the end of the C array
    assert_eq!(lines(&mut buffer), ["fghi"]);
}

#[test]
fn break_stops_after_that_line() {
    let mut buffer = RingBuffer::new(64).unwrap();
    buffer.push(b"one\ntwo\nthree\n");
    let mut seen = Vec::new();
    let calls = buffer.drain_lines(|line| {
        seen.push(line.to_vec());
        if line == b"two" {
            ControlFlow::Break(())
        } else {
            ControlFlow::Continue(())
        }
    });
    assert_eq!(calls, 2);
    assert_eq!(seen, [b"one".to_vec(), b"two".to_vec()]);
    assert_eq!(lines(&mut buffer), ["three"]);
}

#[test]
fn the_closure_can_borrow_and_mutate_its_environment() {
    let mut buffer = RingBuffer::new(64).unwrap();
    buffer.push(b"3\n4\n5\n");
    let mut total = 0;
    let factor = 10;
    buffer.drain_lines(|line| {
        total += factor * std::str::from_utf8(line).unwrap().parse::<i32>().unwrap();
        ControlFlow::Continue(())
    });
    assert_eq!(total, 120);
}

#[test]
fn a_panic_in_the_closure_crosses_back_into_rust_safely() {
    let mut buffer = RingBuffer::new(64).unwrap();
    buffer.push(b"ok\nboom\nlater\n");
    let mut seen = 0;
    let result = panic::catch_unwind(AssertUnwindSafe(|| {
        buffer.drain_lines(|line| {
            seen += 1;
            if line == b"boom" {
                panic!("bad line");
            }
            ControlFlow::Continue(())
        })
    }));
    let payload = result.expect_err("the panic must reach the caller");
    assert_eq!(payload.downcast_ref::<&str>(), Some(&"bad line"));
    assert_eq!(seen, 2, "no line after the panic");
    assert_eq!(lines(&mut buffer), ["later"], "the buffer is still usable");
}
