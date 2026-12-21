//! Endpoints from a configuration file, on the 2021 edition: no let chains.

/// A host and a port, such as `db.local:5432`.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Endpoint {
    pub host: String,
    pub port: u16,
}

/// Parses `host:port`; `None` when the text is not a valid endpoint.
pub fn parse_endpoint(text: &str) -> Option<Endpoint> {
    todo!("parse {text:?}")
}

/// The first line that parses and whose port is not closed.
pub fn first_open(lines: &[&str], closed: &[u16]) -> Option<Endpoint> {
    todo!("first open endpoint of {} lines, {} closed ports", lines.len(), closed.len())
}
