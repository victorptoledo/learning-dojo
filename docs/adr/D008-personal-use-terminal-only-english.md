# D008 Personal use, terminal only, English repository

- **Status:** accepted
- **Date:** 2026-11-14
- **Area:** platform

## Context

The dojo is built by and for one person, and may later be published.

## Decision

- No accounts, no server, no billing. The interface is the terminal (ratatui).
- Content, code, identifiers and repository documentation are in English. Content is original: roadmap.sh is a topic map, never copied text.

## Consequences

- No login and no web UI on the plan. The hexagonal core ([D002](D002-cargo-workspace-hexagonal-core.md)) keeps a web UI possible.
- Since 2026-12-18 decisions are recorded in English in this folder, with a Portuguese copy in the maintainer's notes ([D087](D087-documentation-lives-in-the-repository.md)).

## Alternatives considered

- A web UI now: not needed.
- Content in Brazilian Portuguese: the maintainer preferred English.
