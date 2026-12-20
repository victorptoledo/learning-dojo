//! A small crate on the 2024 edition.

use std::cell::RefCell;
use std::collections::HashMap;

/// Caches the length of each word.
#[derive(Default)]
pub struct Lengths {
    cache: RefCell<HashMap<String, usize>>,
}

impl Lengths {
    pub fn new() -> Self {
        Self::default()
    }

    /// The cached length of `word`, or its length computed and stored now.
    pub fn lookup(&self, word: &str) -> usize {
        // 2024: the Ref from borrow() is dropped before the else block runs.
        if let Some(length) = self.cache.borrow().get(word) {
            *length
        } else {
            let length = word.chars().count();
            self.cache.borrow_mut().insert(word.to_string(), length);
            length
        }
    }

    /// How many words are cached.
    pub fn cached(&self) -> usize {
        self.cache.borrow().len()
    }
}

unsafe extern "C" {
    // SAFETY: abs from the C library has no preconditions for these inputs.
    safe fn abs(x: i32) -> i32;
}

/// The absolute value, computed by the C library.
pub fn c_abs(x: i32) -> i32 {
    abs(x)
}

/// Doubles a number; exported to C under this exact name.
// SAFETY: no other symbol in the program is called dojo_double.
#[unsafe(no_mangle)]
pub extern "C" fn dojo_double(x: i32) -> i32 {
    x.wrapping_mul(2)
}
