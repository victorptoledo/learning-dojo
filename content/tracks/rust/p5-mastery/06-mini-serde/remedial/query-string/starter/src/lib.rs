/// A value that can appear in a query string; `None` leaves the parameter out.
pub trait QueryValue {
    fn query_value(&self) -> Option<String>;
}

/// A type that writes itself as a query string.
pub trait ToQuery {
    fn to_query(&self) -> String;
}

// todo: QueryValue for bool, i64, u32, str, String, &T and Option<T>.

/// Percent-encodes every byte but the unreserved ones: letters, digits, `-`, `.`, `_` and `~`.
pub fn encode(text: &str) -> String {
    todo!("encode {text:?}")
}

// todo: #[macro_export] macro_rules! impl_to_query
