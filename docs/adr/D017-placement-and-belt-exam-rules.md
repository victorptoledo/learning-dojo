# D017 Placement and Belt Exam rules

- **Status:** accepted
- **Date:** 2026-11-14
- **Area:** method

## Context

Implementing [D004](D004-placement-by-phase-milestones.md) raised cases it did not settle.

## Decision

- The test (`P`) is offered once, on a track not yet started. `Esc` leaves without saving.
- A skipped node counts as done for unlocking but gives no XP until confirmed.
- **Belt Exam:** the checkpoint of the last fully skipped phase; with no full phase skipped, the first checkpoint after the skipped nodes. It is never skipped itself.
- Passing it completes every skipped node with full XP. Failing its quiz sends back only the skipped nodes that teach the skills of the wrong answers. Failing its kata sends back nothing: the learner fixes and retries.
- Partial phase: skips only nodes whose measured skills are at 0.75 or more.

## Consequences

- An experienced learner skips several phases with a short test and proves it in practice. The placement bank is separate from lesson quizzes.

## Alternatives considered

- XP right on skipping: a guess would earn XP. Require every checkpoint: double exam. Send back the whole phase on failure: punishes what was right.
