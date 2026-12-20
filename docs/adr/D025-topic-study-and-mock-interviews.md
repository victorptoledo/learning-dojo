# D025 Topic study and mock interviews

- **Status:** accepted
- **Date:** 2026-11-14
- **Area:** method

## Context

The maintainer wanted to learn a subject that came up at work, and to prepare for interviews.

## Decision

- **Topic study (`/`):** every skill taught by a ready node is a topic; it lists lessons, katas and checkpoints across tracks. `Q` runs a practice quiz of up to 12 questions. Opening a node in a locked phase is study only: no XP, and the track keeps its order.
- **Mock interview (`I`):** each track has `interview.yaml` with 20+ questions (junior, mid, senior), each with what a strong answer covers and a follow-up. A session asks 8; the learner answers, reveals the key points and rates themselves. `W` opens an answer file; `E` builds an evaluation prompt for an AI.
- None of it changes progress.

## Consequences

- The interview bank must grow with the tracks. Self-rating depends on honesty; the AI prompt is the stricter option.

## Alternatives considered

- Treat it as spaced review: it is not review. Copy question lists from the internet: copyright and uneven quality.
