//! Units of measure: newtypes that make "metres plus seconds" a compile error.

use std::fmt;
use std::iter::Sum;
use std::ops::{Add, Div, Index, Mul, Neg, Sub};

/// A length in metres.
#[derive(Debug, Clone, Copy, PartialEq, PartialOrd, Default)]
pub struct Meters(pub f64);

/// A duration in seconds.
#[derive(Debug, Clone, Copy, PartialEq, PartialOrd, Default)]
pub struct Seconds(pub f64);

/// A speed in metres per second.
#[derive(Debug, Clone, Copy, PartialEq, PartialOrd, Default)]
pub struct MetersPerSecond(pub f64);

/// Add, Sub, Neg, scaling by f64, Sum and Display for a unit.
macro_rules! unit {
    ($name:ident, $symbol:literal) => {
        impl Add for $name {
            type Output = $name;
            fn add(self, other: $name) -> $name {
                $name(self.0 + other.0)
            }
        }
        impl Sub for $name {
            type Output = $name;
            fn sub(self, other: $name) -> $name {
                $name(self.0 - other.0)
            }
        }
        impl Neg for $name {
            type Output = $name;
            fn neg(self) -> $name {
                $name(-self.0)
            }
        }
        impl Mul<f64> for $name {
            type Output = $name;
            fn mul(self, factor: f64) -> $name {
                $name(self.0 * factor)
            }
        }
        impl Mul<$name> for f64 {
            type Output = $name;
            fn mul(self, value: $name) -> $name {
                $name(self * value.0)
            }
        }
        impl Sum for $name {
            fn sum<I: Iterator<Item = $name>>(iter: I) -> $name {
                iter.fold($name(0.0), |total, value| total + value)
            }
        }
        impl<'a> Sum<&'a $name> for $name {
            fn sum<I: Iterator<Item = &'a $name>>(iter: I) -> $name {
                iter.copied().sum()
            }
        }
        impl fmt::Display for $name {
            fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
                match f.precision() {
                    Some(p) => write!(f, "{:.*} {}", p, self.0, $symbol),
                    None => write!(f, "{} {}", self.0, $symbol),
                }
            }
        }
    };
}

unit!(Meters, "m");
unit!(Seconds, "s");
unit!(MetersPerSecond, "m/s");

impl Div<Seconds> for Meters {
    type Output = MetersPerSecond;
    fn div(self, time: Seconds) -> MetersPerSecond {
        MetersPerSecond(self.0 / time.0)
    }
}

impl Mul<Seconds> for MetersPerSecond {
    type Output = Meters;
    fn mul(self, time: Seconds) -> Meters {
        Meters(self.0 * time.0)
    }
}

impl Div<Meters> for Meters {
    type Output = f64;
    fn div(self, other: Meters) -> f64 {
        self.0 / other.0
    }
}

/// A point on a plane, in metres.
#[derive(Debug, Clone, Copy, PartialEq, Default)]
pub struct Point {
    pub x: Meters,
    pub y: Meters,
}

impl Point {
    pub fn new(x: f64, y: f64) -> Point {
        Point { x: Meters(x), y: Meters(y) }
    }

    pub fn distance(self, other: Point) -> Meters {
        Meters((self.x.0 - other.x.0).hypot(self.y.0 - other.y.0))
    }
}

/// A path through points, in order.
#[derive(Debug, Clone, PartialEq, Default)]
pub struct Polyline {
    points: Vec<Point>,
}

impl Polyline {
    pub fn new() -> Polyline {
        Polyline { points: Vec::new() }
    }

    pub fn push(&mut self, point: Point) {
        self.points.push(point);
    }

    pub fn len(&self) -> usize {
        self.points.len()
    }

    pub fn is_empty(&self) -> bool {
        self.points.is_empty()
    }

    /// The sum of the distances between consecutive points.
    pub fn length(&self) -> Meters {
        self.points.windows(2).map(|pair| pair[0].distance(pair[1])).sum()
    }

    /// The lengths of each segment, lazily.
    pub fn segments(&self) -> Segments<'_> {
        Segments { points: &self.points, next: 1 }
    }
}

impl Index<usize> for Polyline {
    type Output = Point;
    fn index(&self, index: usize) -> &Point {
        &self.points[index]
    }
}

impl FromIterator<Point> for Polyline {
    fn from_iter<I: IntoIterator<Item = Point>>(iter: I) -> Polyline {
        Polyline { points: iter.into_iter().collect() }
    }
}

impl<'a> IntoIterator for &'a Polyline {
    type Item = &'a Point;
    type IntoIter = std::slice::Iter<'a, Point>;
    fn into_iter(self) -> Self::IntoIter {
        self.points.iter()
    }
}

impl IntoIterator for Polyline {
    type Item = Point;
    type IntoIter = std::vec::IntoIter<Point>;
    fn into_iter(self) -> Self::IntoIter {
        self.points.into_iter()
    }
}

/// The iterator of segment lengths.
pub struct Segments<'a> {
    points: &'a [Point],
    next: usize,
}

impl Iterator for Segments<'_> {
    type Item = Meters;

    fn next(&mut self) -> Option<Meters> {
        let point = self.points.get(self.next)?;
        let length = self.points[self.next - 1].distance(*point);
        self.next += 1;
        Some(length)
    }

    fn size_hint(&self) -> (usize, Option<usize>) {
        let left = self.points.len().saturating_sub(self.next);
        (left, Some(left))
    }
}

impl ExactSizeIterator for Segments<'_> {}

/// `qty!(3 m)`, `qty!(2.5 s)`, `qty!(1.5 m/s)`, also with a unary minus: `qty!(-1 m)`.
#[macro_export]
macro_rules! qty {
    ($value:literal m / s) => {
        $crate::MetersPerSecond($value as f64)
    };
    (- $value:literal m / s) => {
        $crate::MetersPerSecond(-($value as f64))
    };
    ($value:literal m) => {
        $crate::Meters($value as f64)
    };
    (- $value:literal m) => {
        $crate::Meters(-($value as f64))
    };
    ($value:literal s) => {
        $crate::Seconds($value as f64)
    };
    (- $value:literal s) => {
        $crate::Seconds(-($value as f64))
    };
}

/// `polyline![(0, 0), (3, 4)]` builds a Polyline; a trailing comma is allowed and
/// `polyline![]` is empty. Coordinates are any numeric expressions.
#[macro_export]
macro_rules! polyline {
    () => {
        $crate::Polyline::new()
    };
    ( $( ($x:expr, $y:expr) ),+ $(,)? ) => {{
        let mut line = $crate::Polyline::new();
        $( line.push($crate::Point::new(($x) as f64, ($y) as f64)); )+
        line
    }};
}
