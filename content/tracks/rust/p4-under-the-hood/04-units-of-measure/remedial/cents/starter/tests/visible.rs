use kata::Cents;

#[test]
fn display_has_two_digits() {
    assert_eq!(Cents(1230).to_string(), "12.30");
}

#[test]
fn adding_cents_gives_cents() {
    assert_eq!(Cents(150) + Cents(75), Cents(225));
}
