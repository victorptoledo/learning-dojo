# D002 Cargo workspace with a hexagonal core

- **Status:** accepted
- **Date:** 2026-11-14
- **Area:** platform

## Context

Version 1 was one crate that mixed the interface, file access and rules. Placement, scoring and recommendations need tests that run without a terminal.

## Decision

A Cargo workspace with five crates:

| Crate | Role |
|---|---|
| `dojo-core` | Pure domain: tracks, progress, placement, mastery, careers, exams. Ports as traits. No IO. |
| `dojo-content` | Loads and validates `content/`. |
| `dojo-store` | Progress in SQLite (`rusqlite`), with migrations and the v1 import. |
| `dojo-runner` | Runs kata checks in Docker. |
| `dojo-app` | The `dojo` binary: TUI (ratatui) and subcommands (clap). |

## Consequences

- The core is tested without a terminal (about 236 tests in the workspace) and adapters can be swapped.
- More crates to maintain. `dojo-app` is the largest and holds the screen logic.
- The `dojo-review` crate planned for an AI reviewer was never created (see [D011](D011-local-ai-reviewer-with-ollama.md)).

## Alternatives considered

- One crate with modules: simpler, but couples rules to the UI.
- A web service from the start: too early.
