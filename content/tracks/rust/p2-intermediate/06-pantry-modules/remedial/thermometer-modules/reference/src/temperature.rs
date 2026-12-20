//! Conversions between Celsius and Fahrenheit.

/// Rounds to one decimal place.
fn round_tenth(value: f64) -> f64 {
    (value * 10.0).round() / 10.0
}

/// Degrees Celsius to Fahrenheit, rounded to one decimal.
pub fn to_fahrenheit(celsius: f64) -> f64 {
    round_tenth(celsius * 9.0 / 5.0 + 32.0)
}

/// Degrees Fahrenheit to Celsius, rounded to one decimal.
pub fn to_celsius(fahrenheit: f64) -> f64 {
    round_tenth((fahrenheit - 32.0) * 5.0 / 9.0)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn rounds_to_a_tenth() {
        assert_eq!(round_tenth(36.66), 36.7);
    }
}
