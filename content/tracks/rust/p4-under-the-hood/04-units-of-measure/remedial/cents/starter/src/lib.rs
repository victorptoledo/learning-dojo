use std::fmt;

/// An amount of money in cents. Add the operator traits, Sum and the two macros.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Default)]
pub struct Cents(pub i64);

impl fmt::Display for Cents {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        todo!("write {:?} as units and two digits", self.0)
    }
}
