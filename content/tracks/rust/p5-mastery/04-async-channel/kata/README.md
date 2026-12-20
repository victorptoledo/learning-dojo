# Async Channel

`tokio::sync::mpsc` is how async tasks talk to each other: a bounded queue whose `send` waits
when it is full and whose `recv` waits when it is empty, **without blocking a thread**. Build one
with only the standard library, on the waker contract from *Futures by Hand*.

```rust
let (tx, mut rx) = kata::channel(16);
let tx2 = tx.clone();
tx.send("hello").await?;      // waits while 16 values are queued
while let Some(msg) = rx.recv().await { /* ... */ }   // None once every sender is gone
```

`block_on` is given (the parking executor of the lesson); the channel is yours.

## The rules

- `channel(capacity)` creates a sender and a receiver; at most `capacity` values wait in the
  channel. A capacity of 0 panics.
- `Sender` is `Clone`; there is one `Receiver`.
- `send(value)` returns a future:
  - when there is room, it queues the value, **wakes a receiver that is waiting** and is
    `Ready(Ok(()))`;
  - when the channel is full, it keeps the value, remembers the waker and is `Pending`; a
    `recv` that frees a slot **wakes a waiting sender**;
  - when the receiver is gone, it is `Ready(Err(Closed(value)))`: the caller gets its value back;
  - a pending send that is dropped queues nothing.
- `recv()` returns a future:
  - `Ready(Some(value))` with the oldest value; values from one sender arrive in the order sent;
  - `Pending` when the channel is empty and a sender is alive. It must be woken through the
    waker of its **latest** poll when a value arrives or when the **last** sender is dropped;
  - `Ready(None)` once every sender is gone and every queued value has been received.
- Dropping the receiver wakes every waiting sender (their next poll is `Err(Closed(..))`).
- A pending poll must never wake its own waker: that turns a parked executor into a busy loop.

Share the state between the halves in an `Arc<Mutex<...>>`. The futures run their whole poll
under the lock and never across an `.await`, so a plain `std::sync::Mutex` is enough.

There is 1 test in `tests/visible.rs` and 11 hidden ones, including four producer threads
sending 8,000 values through a channel of 4.
