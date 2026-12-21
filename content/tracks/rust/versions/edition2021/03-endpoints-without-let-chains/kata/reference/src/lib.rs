//! Endpoints from a configuration file, on the 2021 edition: no let chains.

/// A host and a port, such as `db.local:5432`.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Endpoint {
    pub host: String,
    pub port: u16,
}

/// Parses `host:port`; `None` when the text is not a valid endpoint.
pub fn parse_endpoint(text: &str) -> Option<Endpoint> {
    let Some((host, port)) = text.trim().split_once(':') else {
        return None;
    };
    let Ok(port) = port.parse::<u16>() else {
        return None;
    };
    if port == 0 || !valid_host(host) {
        return None;
    }
    Some(Endpoint { host: host.to_string(), port })
}

/// The first line that parses and whose port is not closed.
pub fn first_open(lines: &[&str], closed: &[u16]) -> Option<Endpoint> {
    lines
        .iter()
        .filter_map(|line| parse_endpoint(line))
        .find(|endpoint| !closed.contains(&endpoint.port))
}

fn valid_host(host: &str) -> bool {
    !host.is_empty() && host.chars().all(|c| c.is_ascii_alphanumeric() || c == '.' || c == '-')
}
