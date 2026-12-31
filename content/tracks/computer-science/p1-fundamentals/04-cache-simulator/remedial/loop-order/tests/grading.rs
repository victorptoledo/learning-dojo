use kata::{by_blocks, by_cols, by_rows, copy_misses, misses};

#[test]
fn rows_and_columns() {
    assert_eq!(by_rows(2, 3), [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2)]);
    assert_eq!(by_cols(2, 3), [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2), (1, 2)]);
    assert!(by_rows(0, 3).is_empty());
    assert!(by_cols(2, 0).is_empty());
}

#[test]
fn tiles_and_the_small_ones_at_the_edge() {
    assert_eq!(
        by_blocks(3, 3, 2),
        [(0, 0), (0, 1), (1, 0), (1, 1), (0, 2), (1, 2), (2, 0), (2, 1), (2, 2)]
    );
    assert_eq!(by_blocks(2, 5, 1), by_rows(2, 5));
    assert_eq!(by_blocks(2, 5, 9), by_rows(2, 5));
    let mut all = by_blocks(10, 7, 4);
    all.sort();
    assert_eq!(all, by_rows(10, 7));
}

#[test]
fn neighbours_travel_together() {
    assert_eq!(misses(&by_rows(1, 16), 16, 4, 64), 2);
    assert_eq!(misses(&by_rows(1, 16), 16, 4, 8), 16);
    assert_eq!(misses(&[(0, 0), (0, 7), (0, 8), (0, 0)], 16, 4, 64), 2);
}

#[test]
fn a_block_has_only_one_place() {
    // Blocks 0 and 4 fight for line 0, blocks 0 and 1 do not.
    assert_eq!(misses(&[(0, 0), (4, 0), (0, 0), (4, 0)], 8, 4, 64), 4);
    assert_eq!(misses(&[(0, 0), (1, 0), (0, 0), (1, 0)], 8, 4, 64), 2);
}

#[test]
fn columns_are_fine_when_everything_fits() {
    assert_eq!(misses(&by_cols(16, 16), 16, 32, 64), 32);
    assert_eq!(misses(&by_cols(16, 16), 16, 31, 64), 32);
}

#[test]
fn a_transpose_needs_tiles() {
    assert_eq!(copy_misses(&[(0, 0), (0, 1)], 1, 2, 4, 8), 4);
    assert_eq!(copy_misses(&[(0, 0), (0, 1), (1, 0)], 2, 2, 100, 16), 4);
    let (rows, cols) = (60, 68);
    let count = |order: &[(usize, usize)]| copy_misses(order, rows, cols, 64, 64);
    let (by_row, by_tile) = (count(&by_rows(rows, cols)), count(&by_blocks(rows, cols, 8)));
    assert!(by_tile * 2 < by_row, "{by_tile} misses with tiles, {by_row} with rows");
}
