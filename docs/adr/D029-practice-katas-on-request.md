# D029 Practice katas on request

- **Status:** accepted
- **Date:** 2026-11-16
- **Area:** method

## Context

Checks run on every save, so a failing check does not mean the learner is stuck. Automatic detection would be wrong most of the time.

## Decision

- `F` on a kata or checkpoint opens a practice kata from `remedial` in `node.yaml`, on the same skills, in `<workspace>/<track>/practice/`.
- Passing gives 25 practice XP once and commits the folder. It never completes, unlocks or changes the node.
- `verify-katas` checks practice katas too. The pilot covers the Rust track (7 practice katas).

## Consequences

- More drill without AI and without touching progress. Every track with practice katas needs written and verified content.

## Alternatives considered

- Offer automatically after hints or many failed checks. Offer on a failed quiz. A shared bank per skill. Write all 258 at once.
