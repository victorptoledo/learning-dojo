/// A value that can appear in a query string; `None` leaves the parameter out.
pub trait QueryValue {
    fn query_value(&self) -> Option<String>;
}

/// A type that writes itself as a query string.
pub trait ToQuery {
    fn to_query(&self) -> String;
}

impl QueryValue for bool {
    fn query_value(&self) -> Option<String> {
        Some(self.to_string())
    }
}

impl QueryValue for i64 {
    fn query_value(&self) -> Option<String> {
        Some(self.to_string())
    }
}

impl QueryValue for u32 {
    fn query_value(&self) -> Option<String> {
        Some(self.to_string())
    }
}

impl QueryValue for str {
    fn query_value(&self) -> Option<String> {
        Some(self.to_owned())
    }
}

impl QueryValue for String {
    fn query_value(&self) -> Option<String> {
        self.as_str().query_value()
    }
}

impl<T: QueryValue + ?Sized> QueryValue for &T {
    fn query_value(&self) -> Option<String> {
        (**self).query_value()
    }
}

impl<T: QueryValue> QueryValue for Option<T> {
    fn query_value(&self) -> Option<String> {
        self.as_ref().and_then(QueryValue::query_value)
    }
}

/// Percent-encodes every byte but the unreserved ones: letters, digits, `-`, `.`, `_` and `~`.
pub fn encode(text: &str) -> String {
    let mut out = String::new();
    for byte in text.bytes() {
        if byte.is_ascii_alphanumeric() || b"-._~".contains(&byte) {
            out.push(char::from(byte));
        } else {
            out.push_str(&format!("%{byte:02X}"));
        }
    }
    out
}

/// The first expression of a list: the rename when there is one, else the field's name.
#[doc(hidden)]
#[macro_export]
macro_rules! __first {
    ($first:expr $(, $rest:expr)*) => {
        $first
    };
}

/// `impl_to_query!(Search { term, page as "p" })` writes `impl ToQuery for Search`.
#[macro_export]
macro_rules! impl_to_query {
    ($type:ident { $( $field:ident $(as $name:literal)? ),* $(,)? }) => {
        impl $crate::ToQuery for $type {
            fn to_query(&self) -> String {
                let mut pairs: Vec<String> = Vec::new();
                $(
                    if let Some(value) = $crate::QueryValue::query_value(&self.$field) {
                        let name: &str = $crate::__first!($($name,)? stringify!($field));
                        pairs.push(format!("{}={}", $crate::encode(name), $crate::encode(&value)));
                    }
                )*
                pairs.join("&")
            }
        }
    };
}
