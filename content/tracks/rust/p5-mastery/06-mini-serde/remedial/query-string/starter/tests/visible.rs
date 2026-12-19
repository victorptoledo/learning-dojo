use kata::encode;

#[test]
fn spaces_are_encoded() {
    assert_eq!(encode("a b"), "a%20b");
}
