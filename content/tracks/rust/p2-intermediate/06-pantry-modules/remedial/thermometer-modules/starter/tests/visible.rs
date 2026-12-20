use kata::{to_celsius, to_fahrenheit};

#[test]
fn water_boils_at_212_fahrenheit() {
    assert_eq!(to_fahrenheit(100.0), 212.0);
    assert_eq!(to_celsius(212.0), 100.0);
}
