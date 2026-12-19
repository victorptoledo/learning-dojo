use std::future::Future;
use std::pin::Pin;
use std::sync::Arc;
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

/// What the receiver gets when the sender was dropped without sending.
#[derive(Debug, PartialEq, Eq)]
pub struct Canceled;


/// The sending half: used once.
pub struct Sender<T> {
    // todo: share the state with the receiver
    _value: std::marker::PhantomData<T>,
}

/// The receiving half: a future of the value.
pub struct Receiver<T> {
    _value: std::marker::PhantomData<T>,
}

/// A channel for exactly one value.
pub fn oneshot<T>() -> (Sender<T>, Receiver<T>) {
    todo!("create the shared state")
}

impl<T> Sender<T> {
    /// Sends the value, or gives it back when the receiver is gone.
    pub fn send(self, value: T) -> Result<(), T> {
        let _ = value;
        todo!("store the value and wake the receiver")
    }

    /// Whether the receiver was dropped.
    pub fn is_closed(&self) -> bool {
        todo!()
    }
}

impl<T> Future for Receiver<T> {
    type Output = Result<T, Canceled>;

    fn poll(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<Self::Output> {
        let _ = cx;
        todo!("ready with the value, Canceled, or pending with the latest waker")
    }
}
