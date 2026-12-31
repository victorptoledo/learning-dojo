use kata::Dfa;

fn in_base(mut number: usize, base: usize) -> String {
    let mut digits = Vec::new();
    while number > 0 {
        digits.push(char::from(b'0' + (number % base) as u8));
        number /= base;
    }
    digits.iter().rev().collect()
}

#[test]
fn multiples_in_every_base() {
    for base in 2..=10 {
        for n in [1, 2, 3, 6, 7, 10, 13] {
            let machine = Dfa::multiples_of(n, base);
            assert_eq!((machine.accept.len(), machine.next.len()), (n, n));
            for number in 0..400 {
                assert_eq!(machine.accepts(&in_base(number, base)), number % n == 0, "{number}, {n}, base {base}");
            }
        }
    }
}

#[test]
fn a_million_digits_and_strange_letters() {
    let seven = Dfa::multiples_of(7, 10);
    let long = "142856".repeat(200_000);
    assert!(!seven.accepts(&format!("{long}1")) && seven.accepts(&format!("{long}14")));
    assert!(seven.accepts("000"));
    for text in ["7 ", "-7", "7a"] {
        assert!(!seven.accepts(text));
    }
    assert!(!Dfa::multiples_of(1, 2).accepts("2"), "2 is no digit in base 2");
}

#[test]
fn the_complement() {
    let not_three = Dfa::multiples_of(3, 10).complement();
    assert!(not_three.accepts("10") && !not_three.accepts("12") && !not_three.accepts(""));
    assert!(!not_three.accepts("x"));
    assert!(not_three.complement().accepts("12"));
}

#[test]
fn both_at_once() {
    let both = Dfa::multiples_of(4, 10).intersect(&Dfa::multiples_of(6, 10));
    for number in 0..300 {
        assert_eq!(both.accepts(&in_base(number, 10)), number % 12 == 0, "{number}");
    }
    let odd = Dfa::multiples_of(5, 10).intersect(&Dfa::multiples_of(2, 10).complement());
    assert!(odd.accepts("15") && !odd.accepts("20") && !odd.accepts("7"));
}

#[test]
fn machines_that_accept_nothing() {
    let three = Dfa::multiples_of(3, 2);
    assert!(!three.is_empty());
    assert!(three.intersect(&three.complement()).is_empty());
    // State 1 accepts, but nothing leads to it.
    let lonely = Dfa { alphabet: vec!['a'], start: 0, accept: vec![false, true], next: vec![vec![0], vec![0]] };
    assert!(lonely.is_empty());
    let far = Dfa { alphabet: vec!['a'], start: 0, accept: vec![false, false, true], next: vec![vec![1], vec![2], vec![0]] };
    assert!(!far.is_empty());
}

#[test]
fn answers_about_all_numbers() {
    let m = |n| Dfa::multiples_of(n, 10);
    assert!(m(6).is_subset(&m(3)));
    assert!(!m(3).is_subset(&m(6)));
    assert!(m(4).intersect(&m(6)).is_subset(&m(12)) && m(12).is_subset(&m(4).intersect(&m(6))));
    assert!(m(5).is_subset(&m(1)) && !m(1).is_subset(&m(5)));
}
