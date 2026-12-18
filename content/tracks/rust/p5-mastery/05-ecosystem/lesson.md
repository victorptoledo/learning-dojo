# The Rust Ecosystem: serde, clap, HTTP, Databases, Testing and Publishing

The standard library is small on purpose: JSON, command-line parsing, HTTP and databases live in
**crates** from crates.io. A handful of them are so common that knowing them is part of knowing
Rust. This lesson tours them, explains the ideas they are built on, and ends with documenting and
publishing a crate of your own.

## Choosing and adding crates

```bash
cargo add serde --features derive      # edits Cargo.toml for you
cargo add tokio --features full
cargo add --dev proptest               # [dev-dependencies]: tests only
cargo tree                             # what you actually pull in
cargo update                           # newest versions allowed by Cargo.toml
```

`Cargo.toml` versions are **semver requirements**: `serde = "1.0"` means `>=1.0.0, <2.0.0`.
`Cargo.lock` pins exact versions; commit it for applications (and, today, for libraries too).
**Features** switch optional parts of a crate on, and Cargo unifies them across the dependency
graph, so features must only add things. Before adopting a crate, look at downloads, recent
releases, maintainers and open issues on crates.io or lib.rs, and audit with `cargo audit`
(RustSec advisories) or `cargo deny` (licences, duplicates, bans).

## serde: one data model, many formats

serde separates **what a type looks like** from **how a format writes it**:

```text
your type ──Serialize──▶ serde data model ──Serializer──▶ JSON, TOML, YAML, MessagePack, ...
your type ◀─Deserialize── serde data model ◀─Deserializer── the same formats
```

The data model has a few dozen shapes: bool, integers, floats, strings, `Option` (none or some),
unit, sequences, tuples, maps and structs. A type implements `Serialize` by calling the
serializer's methods for those shapes; a format implements `Serializer` once and then works with
every type. That is why `serde_json`, `toml` and `serde_yaml` all accept the same structs.

You almost never write the impls: `#[derive(Serialize, Deserialize)]` generates them, and
attributes adjust the mapping:

```rust
use serde::{Deserialize, Serialize};

#[derive(Debug, Serialize, Deserialize)]
#[serde(rename_all = "camelCase", deny_unknown_fields)]
struct Order {
    order_id: u64,                          // "orderId" in JSON
    #[serde(default)]
    notes: Vec<String>,                     // missing → empty
    #[serde(skip_serializing_if = "Option::is_none")]
    coupon: Option<String>,
    #[serde(rename = "type")]
    kind: Kind,
}

#[derive(Debug, Serialize, Deserialize)]
#[serde(tag = "kind", rename_all = "snake_case")] // {"kind":"pickup","store":3}
enum Kind {
    Delivery { address: String },
    Pickup { store: u32 },
}

let order: Order = serde_json::from_str(text)?;
let back = serde_json::to_string_pretty(&order)?;
```

`serde_json::Value` handles JSON whose shape you do not know. Deserialization validates types for
free: a string where a number should be is an error with the line and column.

## clap: command-line interfaces

```rust
use clap::{Parser, Subcommand};

/// Manage the dojo's katas.
#[derive(Parser)]
#[command(version, about)]
struct Cli {
    /// Print more output (repeat for more)
    #[arg(short, long, action = clap::ArgAction::Count)]
    verbose: u8,
    #[command(subcommand)]
    command: Command,
}

#[derive(Subcommand)]
enum Command {
    /// Run the tests of one kata
    Check {
        slug: String,
        #[arg(long, default_value_t = 60, env = "DOJO_TIMEOUT")]
        timeout: u64,
    },
    List,
}

let cli = Cli::parse();   // --help, --version, errors and exit codes for free
```

Doc comments become the help text; `env` reads a fallback from the environment; `value_enum`
restricts a value to an enum's variants.

## HTTP: reqwest and axum

**reqwest** is the usual HTTP client (async on Tokio, with a `blocking` feature):

```rust
let client = reqwest::Client::builder().timeout(Duration::from_secs(5)).build()?;
let repo: Repo = client.get(url).bearer_auth(token).send().await?
    .error_for_status()?          // 4xx and 5xx become errors
    .json().await?;               // serde does the decoding
```

Reuse one `Client`: it holds the connection pool.

**axum** is the usual server, built by the Tokio team on `tower` and `hyper`. Handlers are plain
async functions whose arguments are **extractors** and whose return value implements
`IntoResponse`:

```rust
use axum::{Router, routing::{get, post}, extract::{Path, State, Json}, http::StatusCode};

async fn get_order(State(db): State<Db>, Path(id): Path<u64>) -> Result<Json<Order>, StatusCode> {
    db.find(id).await.map(Json).ok_or(StatusCode::NOT_FOUND)
}

let app = Router::new()
    .route("/orders/{id}", get(get_order))
    .route("/orders", post(create_order))
    .with_state(db)
    .layer(tower_http::trace::TraceLayer::new_for_http());
let listener = tokio::net::TcpListener::bind("0.0.0.0:3000").await?;
axum::serve(listener, app).await?;
```

Middleware are tower **layers** (timeouts, tracing, compression, CORS), shared with tonic for gRPC.
Actix Web and Rocket are the main alternatives.

## Databases: sqlx and Diesel

**sqlx** is async and runs plain SQL; its `query!` and `query_as!` macros **check the SQL against
a real database at compile time** (or against cached metadata with `cargo sqlx prepare` for
offline builds):

```rust
let pool = sqlx::PgPool::connect(&database_url).await?;
let order = sqlx::query_as!(Order, "SELECT id, total FROM orders WHERE id = $1", id)
    .fetch_optional(&pool).await?;
sqlx::migrate!().run(&pool).await?;      // migrations/ folder, embedded in the binary
```

**Diesel** is a synchronous ORM and query builder with compile-time checked queries from a
generated schema; `diesel-async` adds async. SeaORM is an async ORM in the ActiveRecord style.

## Testing beyond #[test]

- **Doc tests**: code blocks in `///` comments are compiled and run by `cargo test`, so examples
  never go stale.
- **Integration tests** in `tests/` use the crate like an outside user.
- **Property-based testing** with `proptest` (or `quickcheck`): instead of examples, state a
  property that must hold for all inputs; the library generates hundreds of inputs and, on a
  failure, **shrinks** it to a minimal case:

  ```rust
  proptest! {
      #[test]
      fn json_round_trips(order in any_order()) {
          let text = serde_json::to_string(&order).unwrap();
          prop_assert_eq!(serde_json::from_str::<Order>(&text).unwrap(), order);
      }
  }
  ```

  Round trips, invariants ("sorted output is a permutation of the input") and comparing against a
  simple model are the classic properties.
- **Snapshot tests** with `insta`, **mocks** with `mockall`, **benchmarks** with `criterion`,
  **fuzzing** with `cargo fuzz`, and `cargo nextest` as a faster test runner.

## Documenting and publishing a crate

```rust
//! A tiny JSON writer.            (crate-level docs, at the top of lib.rs)

/// Escapes `s` as a JSON string.
///
/// # Examples
///
/// ```
/// assert_eq!(minijson::escape("a\"b"), "\"a\\\"b\"");
/// ```
///
/// # Errors / # Panics / # Safety   (the conventional sections)
pub fn escape(s: &str) -> String { /* ... */ }
```

`cargo doc --open` builds the HTML; intra-doc links like ``[`Value`]`` link to items; `#![warn(missing_docs)]`
keeps coverage up. docs.rs builds the docs of every published crate.

To publish: fill `description`, `license`, `repository`, `readme`, `keywords` and `categories`
in `Cargo.toml`, `cargo publish --dry-run`, then `cargo publish` (a crates.io token from
`cargo login`, or trusted publishing from CI). Versions are permanent: `cargo yank` stops new
projects from picking a broken version but never deletes it. Follow semver strictly; tools such as
`cargo-semver-checks` catch accidental breaking changes, and `rust-version` declares the minimum
supported Rust.

## Summary

- Add crates with `cargo add`, understand semver requirements, features and the lock file, and
  audit what you pull in.
- serde: types map to a data model, formats map from it; derive plus attributes covers most needs.
- clap for CLIs, reqwest and axum for HTTP, sqlx or Diesel for databases.
- Test with doc tests, integration tests and properties; document with `///` and publish with care,
  because versions are forever.

## Further reading

- serde: data model <https://serde.rs/data-model.html> and attributes <https://serde.rs/attributes.html>
- clap derive tutorial: <https://docs.rs/clap/latest/clap/_derive/_tutorial/index.html>
- axum: <https://docs.rs/axum/latest/axum/>
- sqlx: <https://github.com/launchbadge/sqlx>
- The proptest book: <https://proptest-rs.github.io/proptest/>
- The Cargo Book, "Publishing on crates.io": <https://doc.rust-lang.org/cargo/reference/publishing.html>
- The rustdoc book: <https://doc.rust-lang.org/rustdoc/>
