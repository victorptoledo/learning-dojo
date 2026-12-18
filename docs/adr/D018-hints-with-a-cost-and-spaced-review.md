# D018 Hints with a cost and spaced review, without AI

- **Status:** accepted
- **Date:** 2026-11-14
- **Area:** method

## Context

Mentoring had to work without AI.

## Decision

- **Hints:** up to 3 per kata (`kata.hints`): a guiding question, the concept and where it goes, a partial skeleton. `H` opens one at a time. Each hint opened before completion costs 10% of the kata's XP (at most 30%), checkpoints included.
- **Spaced review:** questions from completed quizzes come back after 1, 3, 7, 21 and 60 days; right moves one step on, wrong goes back to the start. `R` opens up to 8 due questions. Review gives practice XP (5 per right answer), separate from track XP, and counts for the streak.

## Consequences

- Help without AI, at a small price; existing quizzes double as review material.
- Fixed intervals are less precise than FSRS or SM-2, which is enough for personal use.

## Alternatives considered

- Free hints: no reason to try first. No hints on Belt Exams: the maintainer preferred a uniform cost.
