//! A bounded async channel built on the waker contract, with only the standard library.

use std::collections::VecDeque;
use std::fmt;
use std::future::Future;
use std::pin::Pin;
use std::sync::{Arc, Mutex};
use std::task::{Context, Poll, Wake, Waker};

use std::thread::{self, Thread};

/// Runs a future to completion on the current thread, parking while it is pending. Given.
pub fn block_on<F: Future>(future: F) -> F::Output {
    struct Unparker(Thread);
    impl Wake for Unparker {
        fn wake(self: Arc<Self>) {
            self.0.unpark();
        }
    }
    let waker = Waker::from(Arc::new(Unparker(thread::current())));
    let mut cx = Context::from_waker(&waker);
    let mut future = std::pin::pin!(future);
    loop {
        if let Poll::Ready(output) = future.as_mut().poll(&mut cx) {
            return output;
        }
        thread::park();
    }
}

/// The value a `send` gives back when the receiver is gone.
#[derive(PartialEq, Eq)]
pub struct Closed<T>(pub T);

impl<T> fmt::Debug for Closed<T> {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str("Closed(..)")
    }
}

struct Shared<T> {
    // todo: what the two halves share: the queue, the capacity, who is still alive, and the
    // wakers of whoever is waiting.
    queue: VecDeque<T>,
    capacity: usize,
}

/// A bounded channel: at most `capacity` values wait in it. Panics when `capacity` is 0.
pub fn channel<T>(capacity: usize) -> (Sender<T>, Receiver<T>) {
    todo!("create the shared state; panic when capacity is 0")
}

/// The sending half; clone it for more producers.
pub struct Sender<T> {
    shared: Arc<Mutex<Shared<T>>>,
}

/// The receiving half; there is exactly one.
pub struct Receiver<T> {
    shared: Arc<Mutex<Shared<T>>>,
}

impl<T> Sender<T> {
    /// Waits for room, then queues `value`; `Err(Closed(value))` when the receiver is gone.
    pub fn send(&self, value: T) -> Send<'_, T> {
        Send { sender: self, value: Some(value) }
    }
}

impl<T> Clone for Sender<T> {
    fn clone(&self) -> Sender<T> {
        todo!("one more sender")
    }
}

impl<T> Drop for Sender<T> {
    fn drop(&mut self) {
        // todo: one sender less; the last one must wake a waiting receiver
    }
}

impl<T> Receiver<T> {
    /// The next value in order; `None` once every sender is gone and the queue is empty.
    pub fn recv(&mut self) -> Recv<'_, T> {
        Recv { receiver: self }
    }
}

impl<T> Drop for Receiver<T> {
    fn drop(&mut self) {
        // todo: the receiver is gone; wake every waiting sender
    }
}

/// The future of `Sender::send`.
pub struct Send<'a, T> {
    sender: &'a Sender<T>,
    value: Option<T>,
}

// The value is only moved, never pinned, so the future can be Unpin whatever T is.
impl<T> Unpin for Send<'_, T> {}

impl<T> Future for Send<'_, T> {
    type Output = Result<(), Closed<T>>;

    fn poll(mut self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<Self::Output> {
        todo!("queue the value if there is room, otherwise wait for it")
    }
}

/// The future of `Receiver::recv`.
pub struct Recv<'a, T> {
    receiver: &'a mut Receiver<T>,
}

impl<T> Future for Recv<'_, T> {
    type Output = Option<T>;

    fn poll(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<Option<T>> {
        todo!("the next value, None when the senders are gone, or wait")
    }
}
