# D006 Shared skill taxonomy

- **Status:** accepted
- **Date:** 2026-11-14
- **Area:** method

## Context

Placement, practice, careers and recommendations need one common scale.

## Decision

Skills live in `content/skills/`: per-track skills (`rust.control-flow.loops`) map to general skills (`core.control-flow`). Node objectives, questions and career requirements point to skills. Mastery per skill is stored per learner.

## Consequences

- Recommendations, practice and topic study work by skill across tracks.
- The taxonomy must stay coherent; `content validate` checks that cited skills exist.

## Alternatives considered

- Free tags: become a mess. Only per-node prerequisites: do not cross tracks.

## Revisions

- **2026-12-31:** skills no longer map to general skills (`maps_to`), and careers no longer point to skills. No content used either one.
