# D087 Documentation and decisions live in the repository, in English

- **Status:** accepted
- **Date:** 2026-12-18
- **Area:** platform

## Context

Documentation was split between the repository (English: README, `docs/architecture.md`) and the maintainer's Obsidian vault (Portuguese: 85 decisions, plans, backlog, log). The copies drifted: the README said every track has five phases, the architecture still showed milestones of 2026-11-14, and 55 of the 85 decisions described the content of one track rather than a choice about the project.

## Decision

- The repository is the single source for how the dojo works and why: `README.md` for users, `docs/` for the system, `docs/adr/` for decisions, `docs/tracks/` for each track's design.
- Decision records keep their `Dxxx` numbers and use the template in [docs/adr/README.md](README.md). A decision is a choice about the project as a whole; the design of one track lives in its track page.
- The vault keeps what is personal and transient, in Portuguese: backlog, log and the project note, with links here.
- Old documents are archived, never deleted: `docs/archive/` in the repository and an archive folder in the vault keep the original texts, including the full Portuguese text of every decision.

## Consequences

- One place to read and to update. Decisions are versioned with the code they shape.
- Decisions are now written in English, while the maintainer's working notes stay in Portuguese.

## Alternatives considered

- Keep decisions in the vault in Portuguese: the maintainer's usual standard, but the repository is public and in English ([D008](D008-personal-use-terminal-only-english.md)).
