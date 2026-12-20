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

// ---- Serialize for the standard types ---------------------------------------------------

macro_rules! serialize_as {
    ($method:ident as $wide:ty: $($t:ty),*) => {
        $(impl Serialize for $t {
            fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
                serializer.$method(<$wide>::from(*self))
            }
        })*
    };
}

serialize_as!(serialize_i64 as i64: i8, i16, i32, i64);
serialize_as!(serialize_u64 as u64: u8, u16, u32, u64);
serialize_as!(serialize_f64 as f64: f32, f64);

impl Serialize for usize {
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        serializer.serialize_u64(*self as u64)
    }
}

impl Serialize for bool {
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        serializer.serialize_bool(*self)
    }
}

impl Serialize for str {
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        serializer.serialize_str(self)
    }
}

impl Serialize for String {
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        serializer.serialize_str(self)
    }
}

impl<T: Serialize> Serialize for Option<T> {
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        match self {
            Some(value) => serializer.serialize_some(value),
            None => serializer.serialize_none(),
        }
    }
}

impl<T: Serialize> Serialize for [T] {
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        let mut seq = serializer.serialize_seq(Some(self.len()))?;
        for element in self {
            seq.serialize_element(element)?;
        }
        seq.end()
    }
}

impl<T: Serialize> Serialize for Vec<T> {
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        self.as_slice().serialize(serializer)
    }
}

impl<T: Serialize + ?Sized> Serialize for &T {
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        (**self).serialize(serializer)
    }
}

// ---- The JSON format ------------------------------------------------------------------

/// Writes `value` as compact JSON. See README.md for the exact rules.
pub fn to_json<T: Serialize + ?Sized>(value: &T) -> Result<String, JsonError> {
    let mut out = String::new();
    value.serialize(Json { out: &mut out })?;
    Ok(out)
}

struct Json<'a> {
    out: &'a mut String,
}

struct JsonSeq<'a> {
    out: &'a mut String,
    first: bool,
}

struct JsonStruct<'a> {
    out: &'a mut String,
    first: bool,
}

fn write_string(out: &mut String, s: &str) {
    out.push('"');
    for c in s.chars() {
        match c {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            '\u{8}' => out.push_str("\\b"),
            '\u{c}' => out.push_str("\\f"),
            c if (c as u32) < 0x20 => out.push_str(&format!("\\u{:04x}", c as u32)),
            c => out.push(c),
        }
    }
    out.push('"');
}

impl<'a> Serializer for Json<'a> {
    type Ok = ();
    type Error = JsonError;
    type SerializeSeq = JsonSeq<'a>;
    type SerializeStruct = JsonStruct<'a>;

    fn serialize_bool(self, v: bool) -> Result<(), JsonError> {
        self.out.push_str(if v { "true" } else { "false" });
        Ok(())
    }

    fn serialize_i64(self, v: i64) -> Result<(), JsonError> {
        self.out.push_str(&v.to_string());
        Ok(())
    }

    fn serialize_u64(self, v: u64) -> Result<(), JsonError> {
        self.out.push_str(&v.to_string());
        Ok(())
    }

    fn serialize_f64(self, v: f64) -> Result<(), JsonError> {
        if !v.is_finite() {
            return Err(JsonError::NonFiniteFloat);
        }
        self.out.push_str(&format!("{v:?}"));
        Ok(())
    }

    fn serialize_str(self, v: &str) -> Result<(), JsonError> {
        write_string(self.out, v);
        Ok(())
    }

    fn serialize_none(self) -> Result<(), JsonError> {
        self.out.push_str("null");
        Ok(())
    }

    fn serialize_some<T: Serialize + ?Sized>(self, value: &T) -> Result<(), JsonError> {
        value.serialize(self)
    }

    fn serialize_unit_variant(self, _name: &'static str, variant: &'static str) -> Result<(), JsonError> {
        write_string(self.out, variant);
        Ok(())
    }

    fn serialize_seq(self, _len: Option<usize>) -> Result<JsonSeq<'a>, JsonError> {
        self.out.push('[');
        Ok(JsonSeq { out: self.out, first: true })
    }

    fn serialize_struct(self, _name: &'static str, _len: usize) -> Result<JsonStruct<'a>, JsonError> {
        self.out.push('{');
        Ok(JsonStruct { out: self.out, first: true })
    }
}

impl SerializeSeq for JsonSeq<'_> {
    type Ok = ();
    type Error = JsonError;

    fn serialize_element<T: Serialize + ?Sized>(&mut self, value: &T) -> Result<(), JsonError> {
        if !self.first {
            self.out.push(',');
        }
        self.first = false;
        value.serialize(Json { out: &mut *self.out })
    }

    fn end(self) -> Result<(), JsonError> {
        self.out.push(']');
        Ok(())
    }
}

impl SerializeStruct for JsonStruct<'_> {
    type Ok = ();
    type Error = JsonError;

    fn serialize_field<T: Serialize + ?Sized>(&mut self, key: &'static str, value: &T) -> Result<(), JsonError> {
        if !self.first {
            self.out.push(',');
        }
        self.first = false;
        write_string(self.out, key);
        self.out.push(':');
        value.serialize(Json { out: &mut *self.out })
    }

    fn end(self) -> Result<(), JsonError> {
        self.out.push('}');
        Ok(())
    }
}

// ---- What #[derive(Serialize)] would generate ---------------------------------------------

/// `impl_serialize!(Point { x, y as "yPos" });` and `impl_serialize!(enum Kind { A, B });`
#[macro_export]
macro_rules! impl_serialize {
    (@key $field:ident) => {
        stringify!($field)
    };
    (@key $field:ident $name:literal) => {
        $name
    };
    (@count) => {
        0usize
    };
    (@count $head:ident $($tail:ident)*) => {
        1usize + $crate::impl_serialize!(@count $($tail)*)
    };
    (enum $ty:ident { $($variant:ident),+ $(,)? }) => {
        impl $crate::Serialize for $ty {
            fn serialize<S: $crate::Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
                match self {
                    $($ty::$variant => serializer.serialize_unit_variant(stringify!($ty), stringify!($variant)),)+
                }
            }
        }
    };
    ($ty:ident { $($field:ident $(as $name:literal)?),* $(,)? }) => {
        impl $crate::Serialize for $ty {
            fn serialize<S: $crate::Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
                #[allow(unused_imports)]
                use $crate::SerializeStruct as _;
                #[allow(unused_mut)]
                let mut state = serializer.serialize_struct(stringify!($ty), $crate::impl_serialize!(@count $($field)*))?;
                $(state.serialize_field($crate::impl_serialize!(@key $field $($name)?), &self.$field)?;)*
                state.end()
            }
        }
    };
}
