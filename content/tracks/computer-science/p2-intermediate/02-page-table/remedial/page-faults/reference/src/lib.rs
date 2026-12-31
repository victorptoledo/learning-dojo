//! Counts the page faults of three policies.

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Policy {
    Fifo,
    Lru,
    Optimal,
}

pub fn faults(pages: &[u32], frames: usize, policy: Policy) -> usize {
    if frames == 0 {
        return pages.len();
    }
    // The first page is always the next to go for Fifo and Lru.
    let mut memory: Vec<u32> = Vec::with_capacity(frames);
    let mut faults = 0;
    for (now, &page) in pages.iter().enumerate() {
        if let Some(place) = memory.iter().position(|&p| p == page) {
            if policy == Policy::Lru {
                memory.remove(place);
                memory.push(page);
            }
            continue;
        }
        faults += 1;
        if memory.len() == frames {
            let victim = match policy {
                Policy::Fifo | Policy::Lru => 0,
                Policy::Optimal => farthest(&memory, &pages[now + 1..]),
            };
            memory.remove(victim);
        }
        memory.push(page);
    }
    faults
}

/// The place of the page whose next use is the farthest away.
fn farthest(memory: &[u32], future: &[u32]) -> usize {
    let next_use = |page: u32| future.iter().position(|&p| p == page).unwrap_or(usize::MAX);
    (0..memory.len()).max_by_key(|&place| next_use(memory[place])).unwrap_or(0)
}

/// The first number of frames where one frame more makes it worse.
pub fn belady(pages: &[u32], policy: Policy, most: usize) -> Option<usize> {
    (1..most).find(|&frames| faults(pages, frames + 1, policy) > faults(pages, frames, policy))
}
