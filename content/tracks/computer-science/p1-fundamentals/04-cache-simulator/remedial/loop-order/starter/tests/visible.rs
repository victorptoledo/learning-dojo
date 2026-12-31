use kata::{by_cols, by_rows, misses};

#[test]
fn rows_are_better_than_columns() {
    // 16 x 16 numbers, a cache with 8 lines of 64 bytes.
    assert_eq!(misses(&by_rows(16, 16), 16, 8, 64), 32);
    assert_eq!(misses(&by_cols(16, 16), 16, 8, 64), 256);
}
