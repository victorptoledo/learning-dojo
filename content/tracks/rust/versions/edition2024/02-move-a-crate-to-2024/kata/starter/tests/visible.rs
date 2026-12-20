use kata::Lengths;

#[test]
fn looks_up_a_new_word() {
    let lengths = Lengths::new();
    assert_eq!(lengths.lookup("ferris"), 6);
}
