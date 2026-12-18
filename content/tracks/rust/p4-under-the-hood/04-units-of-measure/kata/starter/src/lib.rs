//! Units of measure: newtypes that make "metres plus seconds" a compile error.


/// A length in metres.
#[derive(Debug, Clone, Copy, PartialEq, PartialOrd, Default)]
pub struct Meters(pub f64);

/// A duration in seconds.
#[derive(Debug, Clone, Copy, PartialEq, PartialOrd, Default)]
pub struct Seconds(pub f64);

/// A speed in metres per second.
#[derive(Debug, Clone, Copy, PartialEq, PartialOrd, Default)]
pub struct MetersPerSecond(pub f64);

// todo: for Meters, Seconds and MetersPerSecond: Add, Sub and Neg with the same unit, scaling by
// an f64 on either side, Sum (of values and of references) and Display ("3.5 m", "2 s",
// "1.5 m/s", honouring a precision such as {:.2}). A macro_rules! saves writing it three times.
// todo: Meters / Seconds = MetersPerSecond, MetersPerSecond * Seconds = Meters, Meters / Meters = f64.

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
        todo!()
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
        todo!()
    }

    /// The lengths of each segment, lazily.
    pub fn segments(&self) -> Segments<'_> {
        todo!()
    }
}

// todo: Index<usize>, FromIterator<Point>, IntoIterator for &Polyline and for Polyline.

/// The iterator of segment lengths.
pub struct Segments<'a> {
    #[allow(dead_code)]
    points: &'a [Point],
    #[allow(dead_code)]
    next: usize,
}

// todo: Iterator<Item = Meters> for Segments, with an exact size_hint, and ExactSizeIterator.

/// `qty!(3 m)`, `qty!(2.5 s)`, `qty!(1.5 m/s)`, also with a unary minus: `qty!(-1 m)`.
#[macro_export]
macro_rules! qty {
    ($($tokens:tt)*) => {
        todo!("qty!")
    };
}

/// `polyline![(0, 0), (3, 4)]` builds a Polyline; a trailing comma is allowed and
/// `polyline![]` is empty. Coordinates are any numeric expressions.
#[macro_export]
macro_rules! polyline {
    ($($tokens:tt)*) => {
        todo!("polyline!")
    };
}
