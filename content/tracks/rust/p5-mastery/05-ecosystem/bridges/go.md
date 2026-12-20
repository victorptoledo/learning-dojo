---
from: go
status: draft
concept: "The Rust ecosystem"
from_way: "Go modules, encoding/json with struct tags, cobra, net/http, database/sql or sqlc, testing/quick."
native_way: "Cargo, serde with attributes, clap, reqwest and axum, sqlx, proptest."
sensei_tip: "Go puts JSON and HTTP in the standard library; Rust leaves them to crates, so the first step of any service is choosing them. serde attributes play the role of struct tags."
---

| Go | Rust |
| --- | --- |
| `go.mod`, `go get` | `Cargo.toml`, `cargo add` |
| struct tags `json:"id"` | `#[serde(rename = "id")]` |
| cobra | clap |
| net/http | reqwest, axum |
| sqlc | sqlx `query!` |
| testing/quick, rapid | proptest |
| godoc examples | doc tests |
