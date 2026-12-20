use kata::{parse_endpoint, Endpoint};

#[test]
fn parses_a_simple_endpoint() {
    assert_eq!(
        parse_endpoint("db.local:5432"),
        Some(Endpoint { host: "db.local".to_string(), port: 5432 })
    );
}
