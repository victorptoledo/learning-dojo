# D031 Sidequest engine, one stage at a time

- **Status:** accepted
- **Date:** 2026-11-17
- **Area:** content

## Context

[D028](D028-sidequests-are-optional-projects.md) and [D030](D030-sidequests-unlock-by-requirements.md) left the engine open.

## Decision

- **Location:** `content/tracks/<track>/sidequests/<slug>/` with `sidequest.yaml`, the statement and one folder per stage (statement, contract tests, reference, optional starter).
- **One stage at a time, in one folder:** `S` creates the sidequest folder with the first stage's starter; each passed stage opens the next without overwriting the learner's code.
- **Checking:** a stage runs the tests of every stage up to it, so new work cannot break old work. A stage may use another image; results are added up.
- **Reward:** 30 sidequest XP per stage, once, and a badge at the end. This XP is separate from belts, completion and unlocking.
- `verify-katas` checks each stage fails without the reference and passes with it.

## Consequences

- New sidequests reuse the engine unchanged.

## Alternatives considered

- Show every stage at once: loses the step by step. One folder per stage: the project would not grow like a real one.
