---
from: javascript
status: draft
concept: "The Rust ecosystem"
from_way: "npm, JSON.parse with zod, commander or yargs, fetch and Express, Prisma, fast-check."
native_way: "Cargo, serde, clap, reqwest and axum, sqlx, proptest, with Cargo.lock like package-lock.json."
sensei_tip: "Cargo features look like optional peer dependencies, but they are unified across the whole graph: one copy of each crate version with every requested feature on."
---

| Node.js | Rust |
| --- | --- |
| npm, `package.json` | crates.io, `Cargo.toml` |
| zod schemas | serde derive with typed structs |
| commander, yargs | clap |
| fetch, Express | reqwest, axum |
| Prisma | sqlx, SeaORM |
| fast-check | proptest |
| `npm publish` | `cargo publish` |
