# Endpoints Without Let Chains

A service reads a list of endpoints from its configuration, one `host:port` per line. This crate
is on the **2021 edition** (`edition = "2021"` in `Cargo.toml`): `if let ... && let ...` chains do
not compile here. Implement in `src/lib.rs`:

1. `parse_endpoint(text)`: an `Endpoint { host, port }`, or `None` when the text is not valid.
   - Spaces around the whole text are ignored: `"  db.local:5432 "` is valid.
   - It splits at the **first** `:`. The host is everything before it, the port everything after.
   - The host is not empty and has only ASCII letters, digits, `.` and `-`.
   - The port is a whole number from 1 to 65535, with nothing else around it.
2. `first_open(lines, closed)`: the first line that parses and whose port is **not** in
   `closed`, or `None`.

| Text | Result |
| --- | --- |
| `"db.local:5432"` | host `db.local`, port 5432 |
| `"api-1:80"` | host `api-1`, port 80 |
| `"db.local"`, `":80"`, `"db:0"`, `"db:70000"`, `"db: 80"`, `"d b:80"`, `"a:b:80"` | `None` |

> Tip: `let ... else` (Rust 1.65) works in every edition and keeps the steps flat.
