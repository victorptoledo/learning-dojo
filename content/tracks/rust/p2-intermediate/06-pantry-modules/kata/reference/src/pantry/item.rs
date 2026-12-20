use crate::units::parse_grams;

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

/// Splits `name;weight;expires_on` into trimmed fields.
fn split_fields(line: &str) -> Vec<&str> {
    line.split(';').map(str::trim).collect()
}
