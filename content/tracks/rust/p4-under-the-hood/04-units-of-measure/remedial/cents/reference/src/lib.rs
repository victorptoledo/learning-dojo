use std::fmt;
use std::iter::Sum;
use std::ops::{Add, AddAssign, Mul, Neg, Sub};

/// An amount of money in cents.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Default)]
pub struct Cents(pub i64);

impl Add for Cents {
    type Output = Cents;
    fn add(self, other: Cents) -> Cents {
        Cents(self.0 + other.0)
    }
}

impl Sub for Cents {
    type Output = Cents;
    fn sub(self, other: Cents) -> Cents {
        Cents(self.0 - other.0)
    }
}

impl Neg for Cents {
    type Output = Cents;
    fn neg(self) -> Cents {
        Cents(-self.0)
    }
}

impl AddAssign for Cents {
    fn add_assign(&mut self, other: Cents) {
        self.0 += other.0;
    }
}

impl Mul<i64> for Cents {
    type Output = Cents;
    fn mul(self, times: i64) -> Cents {
        Cents(self.0 * times)
    }
}

impl Mul<Cents> for i64 {
    type Output = Cents;
    fn mul(self, amount: Cents) -> Cents {
        Cents(self * amount.0)
    }
}

impl Sum for Cents {
    fn sum<I: Iterator<Item = Cents>>(iter: I) -> Cents {
        iter.fold(Cents(0), Add::add)
    }
}

impl<'a> Sum<&'a Cents> for Cents {
    fn sum<I: Iterator<Item = &'a Cents>>(iter: I) -> Cents {
        iter.copied().sum()
    }
}

impl fmt::Display for Cents {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        let sign = if self.0 < 0 { "-" } else { "" };
        let abs = self.0.unsigned_abs();
        write!(f, "{sign}{}.{:02}", abs / 100, abs % 100)
    }
}

/// `cents!(12, 30)` is `Cents(1230)`; `cents!(-1, 5)` is `Cents(-105)`.
#[macro_export]
macro_rules! cents {
    (- $units:literal, $cents:literal) => {
        $crate::Cents(-($units * 100 + $cents))
    };
    ($units:literal, $cents:literal) => {
        $crate::Cents($units * 100 + $cents)
    };
}

/// The sum of any number of `Cents` expressions.
#[macro_export]
macro_rules! total {
    ( $( $amount:expr ),* $(,)? ) => {{
        #[allow(unused_mut)]
        let mut sum = $crate::Cents(0);
        $( sum += $amount; )*
        sum
    }};
}
