# D016 A checkpoint is a quiz plus an integration kata

- **Status:** accepted
- **Date:** 2026-11-14
- **Area:** method

## Context

Each phase needs proof, not just reading, before the next opens.

## Decision

- A checkpoint is the `99-checkpoint` folder of the phase it closes, with two required parts: a whole-phase quiz (8 questions, 80%) and an integration kata checked in Docker.
- It opens when every other node of the phase is complete and completes when both parts pass, in any order.
- The schema requires `closes_phase`, `quiz` and `kata`.

## Consequences

- The next phase opens only after a practical test. Checkpoints are worth more XP ([D046](D046-variable-phases-with-a-checkpoint-each.md)).

## Alternatives considered

- Quiz only: does not prove the learner writes code. Kata only: misses concepts. Open at any time: allows skipping.
