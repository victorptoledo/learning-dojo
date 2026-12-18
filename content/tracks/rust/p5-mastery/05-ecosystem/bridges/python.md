---
from: python
status: draft
concept: "The Rust ecosystem"
from_way: "pip and PyPI, json and pydantic, argparse or click, requests and FastAPI, SQLAlchemy, Hypothesis."
native_way: "Cargo and crates.io, serde, clap, reqwest and axum, sqlx, proptest."
sensei_tip: "If you know Hypothesis, proptest is the same idea: strategies generate inputs and failures shrink to a minimal example."
---

| Python | Rust |
| --- | --- |
| PyPI, `pyproject.toml` | crates.io, `Cargo.toml` |
| pydantic models | serde derive (validation by types) |
| click, typer | clap derive |
| requests, FastAPI | reqwest, axum |
| SQLAlchemy | sqlx, Diesel, SeaORM |
| Hypothesis | proptest |
| doctest | doc tests in `///` comments |
