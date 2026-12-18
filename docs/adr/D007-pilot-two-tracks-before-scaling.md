# D007 Pilot two tracks before scaling

- **Status:** abandoned
- **Date:** 2026-11-14 (recorded as abandoned 2026-12-18)
- **Area:** method

## Context

The schema, runner, placement and grading had to be validated before writing hundreds of nodes.

## Decision

Complete Rust and Docker first (nodes, checkpoints, question bank, rubrics), then scale the other tracks by AI draft, automatic validation and human review.

## Consequences

Not followed. All 30 tracks were written between 2026-11-14 and 2026-11-16 by parallel AI sessions, before a person went through the Rust track in the terminal. Automatic validation was kept (`content validate`, `verify-katas`); human review was not. On 2026-12-18 the TUI was exercised by a scripted simulation, and the manual run is still pending.

## Alternatives considered

- Scale first and review later, which is what happened.

## Revisions

- 2026-12-18: recorded as abandoned. Human review is now tied to the `reviewed` status ([D086](D086-reviewed-means-human-reviewed.md)).
