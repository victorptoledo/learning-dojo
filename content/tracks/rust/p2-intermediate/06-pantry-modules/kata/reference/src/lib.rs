//! A tiny pantry inventory: weights in `units`, the shelf in `pantry`.

pub mod pantry;
pub mod units;

pub use pantry::{Item, Pantry};
pub use units::{UnitError, parse_grams};
