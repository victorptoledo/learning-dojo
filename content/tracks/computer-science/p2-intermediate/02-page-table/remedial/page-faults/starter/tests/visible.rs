use kata::{Policy, faults};

#[test]
fn three_frames() {
    let pages = [1, 2, 3, 1, 4, 1];
    assert_eq!(faults(&pages, 3, Policy::Fifo), 5);
    assert_eq!(faults(&pages, 3, Policy::Lru), 4);
}
