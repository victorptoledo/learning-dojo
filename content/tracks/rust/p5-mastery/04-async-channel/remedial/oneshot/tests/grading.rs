use kata::{block_on, oneshot, Canceled};
use std::future::Future;
use std::pin::pin;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;
use std::task::{Context, Poll, Wake, Waker};
use std::thread;
use std::time::Duration;

struct Counter(AtomicUsize);
impl Wake for Counter {
    fn wake(self: Arc<Self>) {
        self.0.fetch_add(1, Ordering::SeqCst);
    }
}
fn counting() -> (Arc<Counter>, Waker) {
    let counter = Arc::new(Counter(AtomicUsize::new(0)));
    (Arc::clone(&counter), Waker::from(counter))
}

#[test]
fn a_value_sent_before_the_await_is_ready() {
    let (tx, rx) = oneshot();
    assert_eq!(tx.send(7), Ok(()));
    assert_eq!(block_on(rx), Ok(7));
}

#[test]
fn a_value_from_another_thread_wakes_the_receiver() {
    let (tx, rx) = oneshot();
    let sender = thread::spawn(move || {
        thread::sleep(Duration::from_millis(30));
        tx.send(String::from("done")).unwrap();
    });
    assert_eq!(block_on(rx), Ok(String::from("done")));
    sender.join().unwrap();
}

#[test]
fn a_dropped_sender_cancels() {
    let (tx, rx) = oneshot::<u8>();
    let sender = thread::spawn(move || {
        thread::sleep(Duration::from_millis(30));
        drop(tx);
    });
    assert_eq!(block_on(rx), Err(Canceled));
    sender.join().unwrap();
}

#[test]
fn a_dropped_receiver_gives_the_value_back() {
    let (tx, rx) = oneshot();
    assert!(!tx.is_closed());
    drop(rx);
    assert!(tx.is_closed());
    assert_eq!(tx.send(vec![1, 2]), Err(vec![1, 2]));
}

#[test]
fn the_latest_waker_is_woken_once() {
    let (tx, rx) = oneshot();
    let mut rx = pin!(rx);
    let (first, first_waker) = counting();
    let (second, second_waker) = counting();
    assert!(rx.as_mut().poll(&mut Context::from_waker(&first_waker)).is_pending());
    assert!(rx.as_mut().poll(&mut Context::from_waker(&second_waker)).is_pending());
    assert_eq!(first.0.load(Ordering::SeqCst) + second.0.load(Ordering::SeqCst), 0, "a pending poll wakes nobody");
    tx.send(1).unwrap();
    assert_eq!(first.0.load(Ordering::SeqCst), 0);
    assert_eq!(second.0.load(Ordering::SeqCst), 1);
    assert_eq!(rx.as_mut().poll(&mut Context::from_waker(&second_waker)), Poll::Ready(Ok(1)));
}
