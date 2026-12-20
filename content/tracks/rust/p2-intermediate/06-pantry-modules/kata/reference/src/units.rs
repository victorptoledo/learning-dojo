//! Weights written by people, such as `500g` or `1.5kg`.

/// Why a weight could not be read.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum UnitError {
    Empty,
    UnknownUnit,
    BadNumber,
}

/// Parses a weight in grams (`500g`) or kilograms with up to three decimals (`1.5kg`).
///
/// ```
/// use kata::units::{UnitError, parse_grams};
///
/// assert_eq!(parse_grams("1.5kg"), Ok(1500));
/// assert_eq!(parse_grams(" 250 g "), Ok(250));
/// assert_eq!(parse_grams("5lb"), Err(UnitError::UnknownUnit));
/// ```
pub fn parse_grams(text: &str) -> Result<u32, UnitError> {
    let text = text.trim();
    if text.is_empty() {
        return Err(UnitError::Empty);
    }
    if let Some(number) = text.strip_suffix("kg") {
        kilograms(number.trim())
    } else if let Some(number) = text.strip_suffix('g') {
        whole(number.trim())
    } else {
        Err(UnitError::UnknownUnit)
    }
}

fn whole(digits: &str) -> Result<u32, UnitError> {
    if digits.is_empty() || !digits.bytes().all(|byte| byte.is_ascii_digit()) {
        return Err(UnitError::BadNumber);
    }
    digits.parse().map_err(|_| UnitError::BadNumber)
}

fn kilograms(number: &str) -> Result<u32, UnitError> {
    let (integer, fraction) = number.split_once('.').unwrap_or((number, "000"));
    if fraction.is_empty() || fraction.len() > 3 {
        return Err(UnitError::BadNumber);
    }
    let padded = format!("{fraction:0<3}");
    whole(integer)?
        .checked_mul(1000)
        .and_then(|grams| grams.checked_add(whole(&padded).ok()?))
        .ok_or(UnitError::BadNumber)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn kilograms_become_exact_grams() {
        assert_eq!(parse_grams("0.1kg"), Ok(100));
        assert_eq!(parse_grams("0.125kg"), Ok(125));
        assert_eq!(parse_grams("2kg"), Ok(2000));
    }

    #[test]
    fn grams_must_be_whole() {
        assert_eq!(parse_grams("1.5g"), Err(UnitError::BadNumber));
    }
}
