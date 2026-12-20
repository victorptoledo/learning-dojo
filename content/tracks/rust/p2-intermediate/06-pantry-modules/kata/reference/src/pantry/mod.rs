//! What is on the shelf and when it expires.

mod item;

pub use item::Item;

#[derive(Debug, Default)]
pub struct Pantry {
    items: Vec<Item>,
}

impl Pantry {
    pub fn new() -> Self {
        Self::default()
    }

    pub fn add(&mut self, item: Item) {
        self.items.push(item);
    }

    pub fn total_grams(&self) -> u32 {
        self.items.iter().map(|item| item.grams).sum()
    }

    /// The items that expire on `day` or before, soonest first.
    pub fn expiring_by(&self, day: u32) -> Vec<&Item> {
        let mut items: Vec<&Item> = self
            .items
            .iter()
            .filter(|item| item.expires_on <= day)
            .collect();
        items.sort_by_key(|item| item.expires_on);
        items
    }
}
