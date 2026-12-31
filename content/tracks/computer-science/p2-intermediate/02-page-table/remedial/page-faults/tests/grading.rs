use kata::{Policy, belady, faults};

const ALL: [Policy; 3] = [Policy::Fifo, Policy::Lru, Policy::Optimal];
const SURPRISE: [u32; 12] = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5];
const BOOK: [u32; 20] = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1];

#[test]
fn the_example_of_every_book() {
    assert_eq!(ALL.map(|policy| faults(&BOOK, 3, policy)), [15, 12, 9]);
}

#[test]
fn small_cases() {
    for policy in ALL {
        assert_eq!(faults(&[], 3, policy), 0);
        assert_eq!(faults(&[1, 1, 1], 0, policy), 3);
        assert_eq!(faults(&[1, 1, 1, 2, 2, 1], 1, policy), 3);
        assert_eq!(faults(&BOOK, 100, policy), 6, "only the first use of each page");
    }
}

#[test]
fn a_page_can_come_back() {
    assert_eq!(faults(&[1, 2, 3, 1], 2, Policy::Lru), 4);
    assert_eq!(faults(&[1, 2, 1, 3, 1], 2, Policy::Lru), 3);
    assert_eq!(faults(&[1, 2, 1, 3, 1], 2, Policy::Fifo), 4);
    assert_eq!(faults(&[1, 2, 3, 1, 2], 2, Policy::Optimal), 4);
}

#[test]
fn a_page_that_is_never_used_again_goes_first() {
    assert_eq!(faults(&[1, 2, 3, 4, 2, 3, 4, 2, 3, 4], 3, Policy::Optimal), 4);
}

#[test]
fn the_surprise() {
    assert_eq!(faults(&SURPRISE, 3, Policy::Fifo), 9);
    assert_eq!(faults(&SURPRISE, 4, Policy::Fifo), 10);
    assert_eq!(belady(&SURPRISE, Policy::Fifo, 6), Some(3));
    assert_eq!(belady(&SURPRISE, Policy::Fifo, 4), Some(3));
    assert_eq!(belady(&SURPRISE, Policy::Fifo, 3), None);
    assert_eq!(belady(&SURPRISE, Policy::Lru, 9), None);
    assert_eq!(belady(&SURPRISE, Policy::Optimal, 9), None);
    assert_eq!(belady(&[], Policy::Fifo, 0), None);
}

#[test]
fn nobody_beats_the_optimal_policy() {
    let mut seed = 7u32;
    for _ in 0..200 {
        let pages: Vec<u32> = (0..60)
            .map(|_| {
                seed = seed.wrapping_mul(1_103_515_245).wrapping_add(12_345);
                (seed >> 16) % 8
            })
            .collect();
        for frames in 1..8 {
            let [fifo, lru, best] = ALL.map(|policy| faults(&pages, frames, policy));
            assert!(best <= fifo && best <= lru, "{pages:?} with {frames} frames");
        }
        assert_eq!(belady(&pages, Policy::Lru, 9), None);
        assert_eq!(belady(&pages, Policy::Optimal, 9), None);
    }
}
