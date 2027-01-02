# D026 Kata images for Docker, SQL and Python

- **Status:** accepted (revised 2027-01-02)
- **Date:** 2026-11-15
- **Area:** kata environments

## Context

The Docker, SQL and Python tracks needed checks the existing images could not run.

## Decision

- **Docker:** the learner writes a `Dockerfile` (sometimes `compose.yaml`); it is built on the host with a throwaway tag and no network, run once without network or capabilities, and checked by `dojo-docker` with hadolint and bats. Everything is deleted afterwards.
- **SQL:** `dojo-sql` starts a throwaway PostgreSQL 17 inside the container, loads `fixture/` and compares the learner's query results; each test is rolled back. `play` opens psql.
- **Python:** `dojo-python` with Python 3.15, pytest and ruff; unwritten code is `raise NotImplementedError("todo ...")`.
- **System Design** katas run in Java on `dojo-java`.

## Consequences

- Learners need no JDK, Python or PostgreSQL locally. The Docker image pulls base images on the first check.

## Alternatives considered

- Docker-in-Docker or mounting the socket: unsafe. SQLite instead of PostgreSQL: poorer dialect.

## Revisions

- **2027-01-02:** the learner's Dockerfile may only use the images the exercises ask for: `alpine`, `golang`, `gcr.io/distroless/static-debian13` and `scratch`, with any tag or digest. The list is in the Rust code, as in [D096](D096-closed-list-of-host-programs.md), and BuildKit's source policy enforces it. A Docker older than BuildKit 0.11 ignores the policy.
