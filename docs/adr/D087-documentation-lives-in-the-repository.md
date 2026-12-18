# D087 English documentation in the repository, Portuguese notes for the maintainer

- **Status:** accepted
- **Date:** 2026-12-18
- **Area:** platform

## Context

Documentation was split between the repository (English: README, `docs/architecture.md`) and the maintainer's Obsidian vault (Portuguese: 85 decisions, plans, backlog, log). The copies drifted: the README said every track has five phases, the architecture still showed milestones of 2026-11-14, and 55 of the 85 decisions described the content of one track rather than a choice about the project.

## Decision

- The repository is the source for collaborators, in English: `README.md` for users, `docs/` for the system, `docs/adr/` for decisions, `docs/tracks/` for each track's design.
- Decision records keep their `Dxxx` numbers and use the template in [docs/adr/README.md](README.md). A decision is a choice about the project as a whole; the design of one track lives in its track page.
- The maintainer keeps their own documentation in Portuguese in their Obsidian vault: the same decisions (one section per decision, same numbers), architecture and guides, plus backlog, log and the project note. A new decision is written in both places, with the same number and the same rule.
- Old documents are archived, never deleted: `docs/archive/` here and an archive folder in the vault keep the original texts.

## Consequences

- Collaborators find everything in English next to the code; the maintainer reads their own notes in Portuguese.
- Two copies of each decision must be kept in step. The English record in this folder wins if they ever differ.

## Alternatives considered

- Decisions only in the vault, in Portuguese: collaborators could not read them, and the repository is public and in English ([D008](D008-personal-use-terminal-only-english.md)).
- Only the English records: the documentation is for the maintainer first, who prefers Portuguese.
