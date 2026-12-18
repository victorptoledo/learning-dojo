use kata::{block_on, channel};

#[test]
fn values_arrive_in_order() {
    let (tx, mut rx) = channel(4);
    block_on(async {
        tx.send(1).await.unwrap();
        tx.send(2).await.unwrap();
        assert_eq!(rx.recv().await, Some(1));
        assert_eq!(rx.recv().await, Some(2));
    });
}
