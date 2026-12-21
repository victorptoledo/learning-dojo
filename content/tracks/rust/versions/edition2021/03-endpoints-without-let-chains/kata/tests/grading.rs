use kata::{first_open, parse_endpoint, Endpoint};

fn endpoint(host: &str, port: u16) -> Option<Endpoint> {
    Some(Endpoint { host: host.to_string(), port })
}

#[test]
fn valid_endpoints_parse() {
    assert_eq!(parse_endpoint("db.local:5432"), endpoint("db.local", 5432));
    assert_eq!(parse_endpoint("api-1:80"), endpoint("api-1", 80));
    assert_eq!(parse_endpoint("  db.local:5432 \n"), endpoint("db.local", 5432));
    assert_eq!(parse_endpoint("10.0.0.7:65535"), endpoint("10.0.0.7", 65535));
}

#[test]
fn a_missing_colon_host_or_port_is_rejected() {
    assert_eq!(parse_endpoint("db.local"), None);
    assert_eq!(parse_endpoint(":80"), None);
    assert_eq!(parse_endpoint("db.local:"), None);
    assert_eq!(parse_endpoint(""), None);
}

#[test]
fn ports_must_be_whole_numbers_from_1_to_65535() {
    assert_eq!(parse_endpoint("db:0"), None);
    assert_eq!(parse_endpoint("db:70000"), None);
    assert_eq!(parse_endpoint("db: 80"), None);
    assert_eq!(parse_endpoint("db:-1"), None);
    assert_eq!(parse_endpoint("db:8o"), None);
}

#[test]
fn hosts_allow_only_letters_digits_dots_and_dashes() {
    assert_eq!(parse_endpoint("d b:80"), None);
    assert_eq!(parse_endpoint("db_1:80"), None);
    assert_eq!(parse_endpoint("a:b:80"), None);
    assert_eq!(parse_endpoint("DB-Primary.local:80"), endpoint("DB-Primary.local", 80));
}

#[test]
fn first_open_skips_invalid_lines_and_closed_ports() {
    let lines = ["nonsense", "cache:6379", "db:5432", "db-replica:5433"];
    assert_eq!(first_open(&lines, &[]), endpoint("cache", 6379));
    assert_eq!(first_open(&lines, &[6379]), endpoint("db", 5432));
    assert_eq!(first_open(&lines, &[6379, 5432]), endpoint("db-replica", 5433));
    assert_eq!(first_open(&lines, &[6379, 5432, 5433]), None);
    assert_eq!(first_open(&[], &[]), None);
}
