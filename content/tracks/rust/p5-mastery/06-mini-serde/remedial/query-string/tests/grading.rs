use kata::{encode, impl_to_query, QueryValue, ToQuery};

struct Search {
    term: String,
    page: u32,
    exact: bool,
    author: Option<String>,
    offset: Option<i64>,
}

impl_to_query!(Search { term as "q", page, exact, author, offset as "from" });

struct Empty {
    tag: Option<&'static str>,
}

impl_to_query!(Empty { tag, });

#[test]
fn values_know_how_to_appear() {
    assert_eq!(true.query_value(), Some("true".to_string()));
    assert_eq!((-3i64).query_value(), Some("-3".to_string()));
    assert_eq!(7u32.query_value(), Some("7".to_string()));
    assert_eq!("a b".query_value(), Some("a b".to_string()));
    assert_eq!(Some(String::from("x")).query_value(), Some("x".to_string()));
    assert_eq!(None::<u32>.query_value(), None);
}

#[test]
fn only_unreserved_bytes_stay_as_they_are() {
    assert_eq!(encode("Rust-1.85_beta~x"), "Rust-1.85_beta~x");
    assert_eq!(encode("a b&c=d/e?"), "a%20b%26c%3Dd%2Fe%3F");
    assert_eq!(encode("café"), "caf%C3%A9");
    assert_eq!(encode(""), "");
}

#[test]
fn the_macro_writes_fields_in_order_with_renames() {
    let search = Search { term: "async rust".into(), page: 2, exact: false, author: Some("Ana & Bo".into()), offset: Some(-20) };
    assert_eq!(search.to_query(), "q=async%20rust&page=2&exact=false&author=Ana%20%26%20Bo&from=-20");
}

#[test]
fn none_leaves_the_parameter_out() {
    let search = Search { term: "x".into(), page: 1, exact: true, author: None, offset: None };
    assert_eq!(search.to_query(), "q=x&page=1&exact=true");
    assert_eq!(Empty { tag: None }.to_query(), "");
    assert_eq!(Empty { tag: Some("new") }.to_query(), "tag=new");
}
