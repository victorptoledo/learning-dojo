use kata::{Closed, block_on, channel};
use std::future::Future;
use std::pin::pin;
use std::sync::Arc;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::task::{Context, Poll, Wake, Waker};
use std::thread;
use std::time::Duration;

struct Count(AtomicUsize);

impl Wake for Count {
    fn wake(self: Arc<Self>) {
        self.0.fetch_add(1, Ordering::SeqCst);
    }
    fn wake_by_ref(self: &Arc<Self>) {
        self.0.fetch_add(1, Ordering::SeqCst);
    }
}

fn counter() -> (Arc<Count>, Waker) {
    let count = Arc::new(Count(AtomicUsize::new(0)));
    (Arc::clone(&count), Waker::from(count))
}

fn wakes(count: &Arc<Count>) -> usize {
    count.0.load(Ordering::SeqCst)
}

#[test]
fn values_arrive_in_order_and_none_after_the_last_sender() {
    let (tx, mut rx) = channel(8);
    block_on(async {
        for i in 0..5 {
            tx.send(i).await.unwrap();
        }
    });
    drop(tx);
    let got = block_on(async {
        let mut got = Vec::new();
        while let Some(v) = rx.recv().await {
            got.push(v);
        }
        got
    });
    assert_eq!(got, vec![0, 1, 2, 3, 4]);
}

#[test]
fn a_waiting_receiver_is_woken_by_send() {
    let (tx, mut rx) = channel::<&str>(2);
    let (count, waker) = counter();
    let mut cx = Context::from_waker(&waker);
    let mut recv = pin!(rx.recv());
    assert!(recv.as_mut().poll(&mut cx).is_pending());
    assert_eq!(wakes(&count), 0, "a pending poll must not wake itself");
    block_on(tx.send("hello")).unwrap();
    assert_eq!(wakes(&count), 1, "send must wake the waiting receiver");
    assert_eq!(recv.as_mut().poll(&mut cx), Poll::Ready(Some("hello")));
}

#[test]
fn the_receiver_is_woken_through_the_latest_waker() {
    let (tx, mut rx) = channel::<u8>(1);
    let (first, first_waker) = counter();
    let (second, second_waker) = counter();
    let mut recv = pin!(rx.recv());
    assert!(recv.as_mut().poll(&mut Context::from_waker(&first_waker)).is_pending());
    assert!(recv.as_mut().poll(&mut Context::from_waker(&second_waker)).is_pending());
    block_on(tx.send(7)).unwrap();
    assert_eq!(wakes(&first), 0);
    assert_eq!(wakes(&second), 1);
}

#[test]
fn a_full_channel_makes_send_wait_until_a_receive() {
    let (tx, mut rx) = channel(1);
    block_on(tx.send('a')).unwrap();
    let (count, waker) = counter();
    let mut cx = Context::from_waker(&waker);
    let mut send = pin!(tx.send('b'));
    assert!(send.as_mut().poll(&mut cx).is_pending(), "no room: send must wait");
    assert_eq!(wakes(&count), 0);
    assert_eq!(block_on(rx.recv()), Some('a'));
    assert!(wakes(&count) >= 1, "a receive must wake a waiting sender");
    assert_eq!(send.as_mut().poll(&mut cx), Poll::Ready(Ok(())));
    assert_eq!(block_on(rx.recv()), Some('b'));
}

#[test]
fn a_dropped_pending_send_queues_nothing() {
    let (tx, mut rx) = channel(1);
    block_on(tx.send(1)).unwrap();
    {
        let (_count, waker) = counter();
        let mut send = pin!(tx.send(2));
        assert!(send.as_mut().poll(&mut Context::from_waker(&waker)).is_pending());
    }
    assert_eq!(block_on(rx.recv()), Some(1));
    drop(tx);
    assert_eq!(block_on(rx.recv()), None, "the dropped send must not have queued its value");
}

#[test]
fn every_sender_keeps_the_channel_open() {
    let (tx, mut rx) = channel(4);
    let tx2 = tx.clone();
    drop(tx);
    let (count, waker) = counter();
    let mut cx = Context::from_waker(&waker);
    {
        let mut recv = pin!(rx.recv());
        assert!(recv.as_mut().poll(&mut cx).is_pending(), "a clone is still alive");
    }
    block_on(tx2.send(5)).unwrap();
    assert_eq!(block_on(rx.recv()), Some(5));
    let mut recv = pin!(rx.recv());
    assert!(recv.as_mut().poll(&mut cx).is_pending());
    let before = wakes(&count);
    drop(tx2);
    assert_eq!(wakes(&count), before + 1, "dropping the last sender must wake the receiver");
    assert_eq!(recv.as_mut().poll(&mut cx), Poll::Ready(None));
}

#[test]
fn values_sent_before_the_senders_left_are_still_delivered() {
    let (tx, mut rx) = channel(3);
    block_on(async {
        tx.send("x").await.unwrap();
        tx.send("y").await.unwrap();
    });
    drop(tx);
    assert_eq!(block_on(rx.recv()), Some("x"));
    assert_eq!(block_on(rx.recv()), Some("y"));
    assert_eq!(block_on(rx.recv()), None);
}

#[test]
fn sending_to_a_dropped_receiver_gives_the_value_back() {
    let (tx, rx) = channel(2);
    drop(rx);
    assert_eq!(block_on(tx.send(String::from("lost"))), Err(Closed(String::from("lost"))));
}

#[test]
fn dropping_the_receiver_wakes_and_fails_a_waiting_sender() {
    let (tx, rx) = channel(1);
    block_on(tx.send(1)).unwrap();
    let (count, waker) = counter();
    let mut cx = Context::from_waker(&waker);
    let mut send = pin!(tx.send(2));
    assert!(send.as_mut().poll(&mut cx).is_pending());
    drop(rx);
    assert!(wakes(&count) >= 1, "dropping the receiver must wake waiting senders");
    assert_eq!(send.as_mut().poll(&mut cx), Poll::Ready(Err(Closed(2))));
}

#[test]
#[should_panic]
fn a_channel_needs_room() {
    let _ = channel::<i32>(0);
}

#[test]
fn producers_on_threads_meet_back_pressure_and_lose_nothing() {
    let (tx, mut rx) = channel(4);
    let mut handles = Vec::new();
    for producer in 0..4u32 {
        let tx = tx.clone();
        handles.push(thread::spawn(move || {
            block_on(async {
                for i in 0..2000u32 {
                    tx.send((producer, i)).await.unwrap();
                }
            })
        }));
    }
    drop(tx);
    let consumer = thread::spawn(move || {
        block_on(async {
            let mut next = [0u32; 4];
            let mut total = 0;
            while let Some((producer, i)) = rx.recv().await {
                assert_eq!(i, next[producer as usize], "values of one producer arrive in order");
                next[producer as usize] += 1;
                total += 1;
                if total % 997 == 0 {
                    thread::sleep(Duration::from_millis(1));
                }
            }
            total
        })
    });
    for handle in handles {
        handle.join().unwrap();
    }
    assert_eq!(consumer.join().unwrap(), 8000);
}
