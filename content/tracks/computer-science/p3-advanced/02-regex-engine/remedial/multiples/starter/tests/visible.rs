use kata::Dfa;

#[test]
fn multiples_of_three_in_binary() {
    let three = Dfa::multiples_of(3, 2);
    assert!(three.accepts("110"));
    assert!(!three.accepts("111"));
}
