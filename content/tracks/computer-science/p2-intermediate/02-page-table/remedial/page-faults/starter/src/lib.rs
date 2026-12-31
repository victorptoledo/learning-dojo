//! Counts the page faults of three policies.

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Policy {
    Fifo,
    Lru,
    Optimal,
}

pub fn faults(pages: &[u32], frames: usize, policy: Policy) -> usize {
    todo!("faults")
}

/// The first number of frames where one frame more makes it worse.
pub fn belady(pages: &[u32], policy: Policy, most: usize) -> Option<usize> {
    todo!("belady")
}
