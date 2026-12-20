# D011 Local AI reviewer with Ollama

- **Status:** discarded
- **Date:** 2026-11-14 (discarded 2026-12-18)
- **Area:** AI

## Context

The maintainer wanted free AI review of kata solutions. The machine has an 8 GB GPU.

## Decision

An AI review layer using an open model served locally by Ollama (`LocalReviewer`), with an offline fallback, and the model chosen by evals.

## Consequences

Never implemented. The review milestone (M5) was removed from the backlog on 2026-11-26. A pilot on 2026-12-10/11 used a local Qwen model to write kata variants: 0 of 4 batch variants passed the verifier. The AI review need is covered by review prompts for the learner's own AI ([D022](D022-review-prompt-for-the-learners-ai.md)).

## Alternatives considered

- Claude Code through the subscription; the Anthropic API (about USD 0.05 to 0.15 per review); free online tiers.

## Revisions

- 2026-12-18: discarded by the maintainer. Local models may still draft content, but drafts are never `reviewed` without a person ([D086](D086-reviewed-means-human-reviewed.md)).
