//! Counts cache misses for different ways through a table.

/// Bytes of one number.
pub const NUMBER: usize = 8;

/// A row and a column.
pub type Cell = (usize, usize);

pub fn by_rows(rows: usize, cols: usize) -> Vec<Cell> {
    todo!("by_rows")
}

pub fn by_cols(rows: usize, cols: usize) -> Vec<Cell> {
    todo!("by_cols")
}

pub fn by_blocks(rows: usize, cols: usize, side: usize) -> Vec<Cell> {
    todo!("by_blocks")
}

pub fn misses(order: &[Cell], cols: usize, lines: usize, line_size: usize) -> usize {
    todo!("misses")
}

pub fn copy_misses(order: &[Cell], rows: usize, cols: usize, lines: usize, line_size: usize) -> usize {
    todo!("copy_misses")
}
