# Machines for Multiples

Practice for *Regex Engine*. A **DFA** has a few states and no other memory. It reads a text once, letter by letter. That is enough to tell if a number with a million digits is a multiple of seven. Write `Dfa`.

```rust
pub struct Dfa {
    pub alphabet: Vec<char>,
    pub start: usize,
    pub accept: Vec<bool>,          // accept[state]
    pub next: Vec<Vec<usize>>,      // next[state][place of the letter in the alphabet]
}
```

| Method | What it does |
| --- | --- |
| `multiples_of(n, base)` | the machine for all numbers in this base (2 to 10) that are multiples of `n`. It has exactly `n` states: the state is the **remainder** of what was read so far. The empty text counts as 0 |
| `accepts(&self, text)` | is the last state an accepting one? A letter outside the alphabet: `false` |
| `complement(&self)` | accepts exactly the texts of the alphabet that this machine does not accept |
| `intersect(&self, other)` | accepts what both accept, by running both at once: a state of the new machine is a **pair** of states. You can expect the same alphabet |
| `is_empty(&self)` | `true` when the machine accepts no text at all, which means that no accepting state can be reached |

Then you can ask questions about **infinitely** many numbers and get an answer for sure: "every multiple of 6 is a multiple of 3" is true, because `six.intersect(&three.complement())` is empty. Write that as **`is_subset(&self, other)`**.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
