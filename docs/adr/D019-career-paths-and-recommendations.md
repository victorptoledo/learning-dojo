# D019 Career paths and recommendations without AI

- **Status:** accepted
- **Date:** 2026-11-14
- **Area:** method

## Context

Finishing a phase or track should point to what to study next.

## Decision

- Career paths live in `content/careers/*.yaml`: stages whose requirements are "track X up to phase N", "skill Y with N% of its nodes done" or "one of several".
- Skill mastery is the share of catalogue nodes teaching it that are complete; missing content counts as zero.
- The target career is chosen on screen `G`. Open nodes are scored: 0.35 career gap + 0.25 skill missed in review + 0.20 active track + 0.10 track started − 0.10 difficulty jump. The top 3 are shown.

## Consequences

- Explainable. The weights are a first guess, to tune with use. There are 16 career paths.

## Alternatives considered

- An onboarding screen: one more screen before starting. Mastery from quizzes: only checkpoint questions carry skills.

## Revisions

- **2026-12-31:** the "skill Y with N% of its nodes done" requirement and skill mastery were removed; no career used them. The career gap now weighs 0.175, which is what an open node of a needed track already scored, so recommendations do not change.
