//! Counts cache misses for different ways through a table.

/// Bytes of one number.
pub const NUMBER: usize = 8;

/// A row and a column.
pub type Cell = (usize, usize);

pub fn by_rows(rows: usize, cols: usize) -> Vec<Cell> {
    (0..rows).flat_map(|r| (0..cols).map(move |c| (r, c))).collect()
}

pub fn by_cols(rows: usize, cols: usize) -> Vec<Cell> {
    (0..cols).flat_map(|c| (0..rows).map(move |r| (r, c))).collect()
}

pub fn by_blocks(rows: usize, cols: usize, side: usize) -> Vec<Cell> {
    let mut order = Vec::with_capacity(rows * cols);
    for top in (0..rows).step_by(side) {
        for left in (0..cols).step_by(side) {
            for r in top..rows.min(top + side) {
                for c in left..cols.min(left + side) {
                    order.push((r, c));
                }
            }
        }
    }
    order
}

/// Counts the addresses whose block is not in a direct-mapped cache.
fn count(addresses: impl Iterator<Item = usize>, lines: usize, line_size: usize) -> usize {
    let mut cache = vec![None; lines];
    addresses
        .filter(|address| {
            let block = address / line_size;
            cache[block % lines].replace(block) != Some(block)
        })
        .count()
}

pub fn misses(order: &[Cell], cols: usize, lines: usize, line_size: usize) -> usize {
    count(order.iter().map(|&(r, c)| (r * cols + c) * NUMBER), lines, line_size)
}

pub fn copy_misses(order: &[Cell], rows: usize, cols: usize, lines: usize, line_size: usize) -> usize {
    let start_of_b = rows * cols;
    let both = order
        .iter()
        .flat_map(|&(r, c)| [r * cols + c, start_of_b + c * rows + r])
        .map(|number| number * NUMBER);
    count(both, lines, line_size)
}
