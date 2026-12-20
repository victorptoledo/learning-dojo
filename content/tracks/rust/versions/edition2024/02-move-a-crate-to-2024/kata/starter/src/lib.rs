//! A small crate still on the 2021 edition.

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

extern "C" {
    fn abs(x: i32) -> i32;
}

/// The absolute value, computed by the C library.
pub fn c_abs(x: i32) -> i32 {
    // SAFETY: abs from the C library has no preconditions for these inputs.
    unsafe { abs(x) }
}

/// Doubles a number; exported to C under this exact name.
#[no_mangle]
pub extern "C" fn dojo_double(x: i32) -> i32 {
    x.wrapping_mul(2)
}
