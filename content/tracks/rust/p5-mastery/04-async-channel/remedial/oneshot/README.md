# Oneshot

Practice for *Async Channel*. A channel for exactly one value, like `tokio::sync::oneshot`, in
`src/lib.rs`. `block_on` is given.

1. `oneshot()` gives a `Sender` and a `Receiver`. Share their state in an `Arc<Mutex<...>>`.
2. `send(self, value)` stores the value and wakes the receiver if it waits: `Ok(())`. When the
   receiver is gone it gives the value back: `Err(value)`. `is_closed()` says whether the
   receiver is gone.
3. `Receiver` is a `Future` of `Result<T, Canceled>`: `Ready(Ok(value))` once sent,
   `Ready(Err(Canceled))` when the sender was dropped without sending, otherwise `Pending`
   with the waker of this poll stored, replacing any older one.
4. Dropping the sender wakes a waiting receiver. A pending poll never wakes anyone.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
