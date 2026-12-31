# D047 Quizzes shuffled on every attempt

- **Status:** accepted
- **Date:** 2026-11-23
- **Area:** method

## Context

About 85% of correct answers sat at index 1 (Design Patterns: 101 of 101), so quizzes could be passed by remembering positions.

## Decision

Every quiz session (lesson, checkpoint, review, topic practice) and the placement test shuffle the question order and the options of each single-choice question, seeded from the clock. Tests use a fixed seed.

## Consequences

- The position bias stops mattering without rewriting content.
- The authoring bias itself stays in the files. `content validate` prints a note for a track or an exam bank with 60% or more of its right answers at one position; it never fails the check.

## Alternatives considered

- Rewrite every answer position: much work, and the bias returns with the next author. Draw a subset from a larger bank: needs more questions.
