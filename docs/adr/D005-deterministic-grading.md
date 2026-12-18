# D005 Deterministic grading; AI feedback stays outside

- **Status:** accepted (revised 2026-12-18)
- **Date:** 2026-11-14
- **Area:** method

## Context

Grading should cover clean code, patterns and architecture, not only logic, and an AI must never contradict what a test or linter measured.

## Decision

- A kata or checkpoint is graded only by deterministic checks inside the runner image: tests as the gate, plus the language's linters and formatters, and structure tests where a kata teaches design (see the `structure` tests of [D079](D079-katas-in-several-languages.md)).
- AI feedback is outside the grade, through review prompts for the learner's own AI ([D022](D022-review-prompt-for-the-learners-ai.md)).

## Consequences

- Grades are explainable and hard to game.
- Clean code and architecture are only graded where a test or linter can see them. Rubrics per kata were planned but never written (backlog).

## Alternatives considered

- AI only: costly, unstable, hallucinates. Linters only: cannot judge design.

## Revisions

- 2026-12-18: the original decision included an AI reviewer layer with JSON output and an AI mentor. Both were dropped with the review milestone (2026-11-26); see [D011](D011-local-ai-reviewer-with-ollama.md).
