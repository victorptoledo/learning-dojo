---
from: java
status: draft
concept: "The Rust ecosystem"
from_way: "Maven Central, Jackson, picocli, Spring Web, JDBC or Hibernate, JUnit with jqwik, Javadoc."
native_way: "crates.io through Cargo, serde, clap, axum and reqwest, sqlx or Diesel, cargo test with proptest, rustdoc."
sensei_tip: "serde's derive is the compile-time equivalent of Jackson's annotations, but there is no reflection: a missing field is a compile-time decision you make with #[serde(default)]."
---

| Java | Rust |
| --- | --- |
| Maven Central, `pom.xml` | crates.io, `Cargo.toml` |
| Jackson annotations | serde derive and attributes |
| picocli | clap derive |
| Spring Web, `RestClient` | axum, reqwest |
| JDBC, Hibernate | sqlx, Diesel |
| jqwik | proptest |
| Javadoc | rustdoc with doc tests |
