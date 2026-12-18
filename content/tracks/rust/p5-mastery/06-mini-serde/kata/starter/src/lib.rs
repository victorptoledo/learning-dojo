//! mini-serde: serde's design in miniature. Types describe themselves in a small data
//! model (`Serialize`); formats turn that model into text (`Serializer`). One JSON format
//! then works for every type, and every type works with any format.

use std::fmt;

// ---- Given: the data model (do not change) -------------------------------------------

/// A type that can describe itself in the data model.
pub trait Serialize {
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error>;
}

/// A format: one method per shape of the data model.
pub trait Serializer: Sized {
    type Ok;
    type Error;
    type SerializeSeq: SerializeSeq<Ok = Self::Ok, Error = Self::Error>;
    type SerializeStruct: SerializeStruct<Ok = Self::Ok, Error = Self::Error>;

    fn serialize_bool(self, v: bool) -> Result<Self::Ok, Self::Error>;
    fn serialize_i64(self, v: i64) -> Result<Self::Ok, Self::Error>;
    fn serialize_u64(self, v: u64) -> Result<Self::Ok, Self::Error>;
    fn serialize_f64(self, v: f64) -> Result<Self::Ok, Self::Error>;
    fn serialize_str(self, v: &str) -> Result<Self::Ok, Self::Error>;
    fn serialize_none(self) -> Result<Self::Ok, Self::Error>;
    fn serialize_some<T: Serialize + ?Sized>(self, value: &T) -> Result<Self::Ok, Self::Error>;
    fn serialize_unit_variant(self, name: &'static str, variant: &'static str) -> Result<Self::Ok, Self::Error>;
    fn serialize_seq(self, len: Option<usize>) -> Result<Self::SerializeSeq, Self::Error>;
    fn serialize_struct(self, name: &'static str, len: usize) -> Result<Self::SerializeStruct, Self::Error>;
}

/// Returned by `serialize_seq`: receives the elements one by one, then `end`.
pub trait SerializeSeq {
    type Ok;
    type Error;
    fn serialize_element<T: Serialize + ?Sized>(&mut self, value: &T) -> Result<(), Self::Error>;
    fn end(self) -> Result<Self::Ok, Self::Error>;
}

/// Returned by `serialize_struct`: receives the fields one by one, then `end`.
pub trait SerializeStruct {
    type Ok;
    type Error;
    fn serialize_field<T: Serialize + ?Sized>(&mut self, key: &'static str, value: &T) -> Result<(), Self::Error>;
    fn end(self) -> Result<Self::Ok, Self::Error>;
}

/// The only way writing JSON can fail.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum JsonError {
    /// JSON has no NaN or infinity.
    NonFiniteFloat,
}

impl fmt::Display for JsonError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str("JSON cannot represent NaN or infinite numbers")
    }
}

impl std::error::Error for JsonError {}

// ---- Yours: 1. Serialize for the standard types -------------------------------------
// Each impl picks the right shape: signed integers are i64, unsigned are u64, and so on.

macro_rules! todo_impl {
    ($($t:ty),*) => {
        $(impl Serialize for $t {
            fn serialize<S: Serializer>(&self, _serializer: S) -> Result<S::Ok, S::Error> {
                todo!("Serialize for {}", stringify!($t))
            }
        })*
    };
}

todo_impl!(bool, i8, i16, i32, i64, u8, u16, u32, u64, usize, f32, f64, str, String);

impl<T: Serialize> Serialize for Option<T> {
    fn serialize<S: Serializer>(&self, _serializer: S) -> Result<S::Ok, S::Error> {
        todo!("Serialize for Option")
    }
}

impl<T: Serialize> Serialize for [T] {
    fn serialize<S: Serializer>(&self, _serializer: S) -> Result<S::Ok, S::Error> {
        todo!("Serialize for slices")
    }
}

impl<T: Serialize> Serialize for Vec<T> {
    fn serialize<S: Serializer>(&self, _serializer: S) -> Result<S::Ok, S::Error> {
        todo!("Serialize for Vec")
    }
}

impl<T: Serialize + ?Sized> Serialize for &T {
    fn serialize<S: Serializer>(&self, _serializer: S) -> Result<S::Ok, S::Error> {
        todo!("Serialize for references")
    }
}

// ---- Yours: 2. the JSON format --------------------------------------------------------

/// Writes `value` as compact JSON. See README.md for the exact rules.
pub fn to_json<T: Serialize + ?Sized>(value: &T) -> Result<String, JsonError> {
    let _ = value;
    todo!("write a JSON Serializer and use it here")
}

// ---- Yours: 3. what #[derive(Serialize)] would generate --------------------------------

/// `impl_serialize!(Point { x, y as "yPos" });` and `impl_serialize!(enum Kind { A, B });`
#[macro_export]
macro_rules! impl_serialize {
    (enum $ty:ident { $($body:tt)* }) => {
        impl $crate::Serialize for $ty {
            fn serialize<S: $crate::Serializer>(&self, _serializer: S) -> Result<S::Ok, S::Error> {
                todo!(concat!("impl_serialize! for ", stringify!($ty)))
            }
        }
    };
    ($ty:ident { $($body:tt)* }) => {
        impl $crate::Serialize for $ty {
            fn serialize<S: $crate::Serializer>(&self, _serializer: S) -> Result<S::Ok, S::Error> {
                todo!(concat!("impl_serialize! for ", stringify!($ty)))
            }
        }
    };
}
