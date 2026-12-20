//! A tiny pantry inventory. It works, but it all lives in this one file and every item is
//! public. Split it into the `units` and `pantry` modules described in README.md.

/// Why a weight could not be read.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum UnitError {
    Empty,
    UnknownUnit,
    BadNumber,
}

/// Parses a weight in grams, such as `500g`.
pub fn parse_grams(text: &str) -> Result<u32, UnitError> {
    let text = text.trim();
    if text.is_empty() {
        return Err(UnitError::Empty);
    }
    let Some(number) = text.strip_suffix('g') else {
        return Err(UnitError::UnknownUnit);
    };
    let number = number.trim();
    if number.is_empty() || !number.bytes().all(|byte| byte.is_ascii_digit()) {
        return Err(UnitError::BadNumber);
    }
    number.parse().map_err(|_| UnitError::BadNumber)
}

/// Splits `name;weight;expires_on` into trimmed fields.
pub fn split_fields(line: &str) -> Vec<&str> {
    line.split(';').map(str::trim).collect()
}

/// Something on the shelf: its weight in grams and the day it expires.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Item {
    pub name: String,
    pub grams: u32,
    pub expires_on: u32,
}

impl Item {
    /// Reads `rice; 500g; 120`: name, weight and the day number it expires on.
    pub fn parse(line: &str) -> Option<Item> {
        let fields = split_fields(line);
        let [name, weight, day] = fields.as_slice() else {
            return None;
        };
        if name.is_empty() {
            return None;
        }
        Some(Item {
            name: (*name).to_string(),
            grams: parse_grams(weight).ok()?,
            expires_on: day.parse().ok()?,
        })
    }
}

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
