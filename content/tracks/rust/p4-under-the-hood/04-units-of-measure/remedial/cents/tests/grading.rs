use kata::{cents, total, Cents};

#[test]
fn arithmetic_stays_in_cents() {
    assert_eq!(Cents(150) + Cents(75), Cents(225));
    assert_eq!(Cents(150) - Cents(175), Cents(-25));
    assert_eq!(-Cents(40), Cents(-40));
    assert_eq!(Cents(250) * 3, Cents(750));
    assert_eq!(3 * Cents(250), Cents(750));
    let mut wallet = Cents(10);
    wallet += Cents(5);
    assert_eq!(wallet, Cents(15));
}

#[test]
fn sums_by_value_and_by_reference() {
    let prices = vec![Cents(199), Cents(250), Cents(1)];
    assert_eq!(prices.iter().sum::<Cents>(), Cents(450));
    assert_eq!(prices.into_iter().sum::<Cents>(), Cents(450));
    assert_eq!(Vec::<Cents>::new().into_iter().sum::<Cents>(), Cents(0));
}

#[test]
fn display_has_two_digits_and_a_sign_only_when_negative() {
    assert_eq!(Cents(1230).to_string(), "12.30");
    assert_eq!(Cents(-105).to_string(), "-1.05");
    assert_eq!(Cents(7).to_string(), "0.07");
    assert_eq!(Cents(-7).to_string(), "-0.07");
    assert_eq!(Cents(0).to_string(), "0.00");
    assert_eq!(Cents(i64::MIN).to_string(), "-92233720368547758.08");
}

#[test]
fn the_cents_macro_reads_units_then_cents() {
    assert_eq!(cents!(12, 30), Cents(1230));
    assert_eq!(cents!(-1, 5), Cents(-105));
    assert_eq!(cents!(0, 99), Cents(99));
}

#[test]
fn total_adds_any_number_of_amounts() {
    let tip = Cents(100);
    assert_eq!(total![], Cents(0));
    assert_eq!(total![cents!(1, 50)], Cents(150));
    assert_eq!(total![cents!(1, 50), tip, Cents(25) * 2,], Cents(300));
}
