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
        Dfa {
            alphabet: ('0'..='9').take(base).collect(),
            start: 0,
            accept: (0..n).map(|rest| rest == 0).collect(),
            // One more digit makes the number base times larger, plus the digit.
            next: (0..n)
                .map(|rest| (0..base).map(|digit| (rest * base + digit) % n).collect())
                .collect(),
        }
    }

    pub fn accepts(&self, text: &str) -> bool {
        let mut state = self.start;
        for letter in text.chars() {
            let Some(place) = self.alphabet.iter().position(|&a| a == letter) else {
                return false;
            };
            state = self.next[state][place];
        }
        self.accept[state]
    }

    pub fn complement(&self) -> Dfa {
        Dfa { accept: self.accept.iter().map(|a| !a).collect(), ..self.clone() }
    }

    pub fn intersect(&self, other: &Dfa) -> Dfa {
        // The pair (a, b) is the state a * width + b.
        let width = other.accept.len();
        let pairs = || (0..self.accept.len()).flat_map(|a| (0..width).map(move |b| (a, b)));
        Dfa {
            alphabet: self.alphabet.clone(),
            start: self.start * width + other.start,
            accept: pairs().map(|(a, b)| self.accept[a] && other.accept[b]).collect(),
            next: pairs()
                .map(|(a, b)| {
                    let both = self.next[a].iter().zip(&other.next[b]);
                    both.map(|(x, y)| x * width + y).collect()
                })
                .collect(),
        }
    }

    pub fn is_empty(&self) -> bool {
        let mut seen = vec![false; self.accept.len()];
        let mut todo = vec![self.start];
        while let Some(state) = todo.pop() {
            if self.accept[state] {
                return false;
            }
            if !seen[state] {
                seen[state] = true;
                todo.extend(&self.next[state]);
            }
        }
        true
    }

    pub fn is_subset(&self, other: &Dfa) -> bool {
        self.intersect(&other.complement()).is_empty()
    }
}
