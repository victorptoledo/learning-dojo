# D028 Sidequests are optional projects

- **Status:** accepted
- **Date:** 2026-11-15
- **Area:** content

## Context

A kata trains one skill in about 50 minutes with a ready project; a checkpoint integrates one phase. Nothing yet asked the learner to build something from an empty folder, which is closest to real work.

## Decision

- **Optional:** sidequests never block a phase or a belt. They give sidequest XP and a badge, never a belt.
- **Built in stages, checked by contract tests:** each stage's hidden tests check visible behaviour (HTTP API, CLI output, container, manifests), not internal structure.
- **Minimal or empty starter.**
- **Design feedback** through the review prompt ([D022](D022-review-prompt-for-the-learners-ai.md)).
- Unlocking follows [D030](D030-sidequests-unlock-by-requirements.md); the engine follows [D031](D031-sidequest-engine.md).

## Consequences

- A sidequest costs more to write than several katas. Tests too tied to an implementation turn it into a big kata; tests too loose prove nothing.

## Alternatives considered

- Required for belts: mixes their role with checkpoints. Only in `role` tracks: leaves others out. Implementation tests: tie the learner's structure. AI-only grading: contradicts [D005](D005-deterministic-grading.md).
