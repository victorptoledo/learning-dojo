# D004 Placement by phase milestones with a Belt Exam

- **Status:** accepted
- **Date:** 2026-11-14
- **Area:** method

## Context

A learner should be able to skip what they already know. A real adaptive test (IRT/CAT) needs calibration data that does not exist.

## Decision

- Placement goes phase by phase, adaptive within a phase: an entry question, 4 to 6 questions per phase stratified by skill, per-skill mastery as a Beta count, early stop (2 wrong in the first 3), phase mastered at 80% or more, partial between 50% and 80% (skips only nodes whose skills are at 0.75 or more). At most 25 questions.
- A skip is provisional: a checkpoint becomes the **Belt Exam** that confirms it ([D017](D017-placement-and-belt-exam-rules.md)).
- Parameters live in `placement.yaml` and can be recalibrated.

## Consequences

- Simple to explain and test; reuses checkpoints and the question bank.
- Not yet tried by a person end to end in the real terminal.

## Alternatives considered

- IRT/CAT: no data. Self-assessment only: unreliable. Quiz only, no practical confirmation: a guess passes.
