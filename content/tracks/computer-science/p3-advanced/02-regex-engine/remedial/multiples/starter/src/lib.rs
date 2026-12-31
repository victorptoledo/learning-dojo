//! Deterministic finite automata as tables.

#[derive(Debug, Clone)]
pub struct Dfa {
    pub alphabet: Vec<char>,
    pub start: usize,
    pub accept: Vec<bool>,
    /// next[state][place of the letter in the alphabet]
    pub next: Vec<Vec<usize>>,
}

impl Dfa {
    pub fn multiples_of(n: usize, base: usize) -> Dfa {
        todo!("multiples_of")
    }

    pub fn accepts(&self, text: &str) -> bool {
        todo!("accepts")
    }

    pub fn complement(&self) -> Dfa {
        todo!("complement")
    }

    pub fn intersect(&self, other: &Dfa) -> Dfa {
        todo!("intersect")
    }

    pub fn is_empty(&self) -> bool {
        todo!("is_empty")
    }

    pub fn is_subset(&self, other: &Dfa) -> bool {
        todo!("is_subset")
    }
}
