use kata::{block_on, oneshot};

#[test]
fn a_value_sent_before_the_await_is_ready() {
    let (tx, rx) = oneshot();
    assert_eq!(tx.send(7), Ok(()));
    assert_eq!(block_on(rx), Ok(7));
}
