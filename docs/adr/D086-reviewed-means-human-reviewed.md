# D086 `reviewed` means a person reviewed it

- **Status:** accepted
- **Date:** 2026-12-18
- **Area:** content

## Context

`status: draft | reviewed` was meant to mark content a person had reviewed ([D001](D001-content-as-yaml-markdown-json-schema.md), [D007](D007-pilot-two-tracks-before-scaling.md)). In practice AI sessions set `reviewed` once a track passed the strict validation: on 2026-12-18, 15 of 30 tracks and 53 of 819 nodes were `reviewed`, none of them read by a person.

## Decision

- The two values stay: `draft` and `reviewed`.
- `reviewed` is set only after a person has read and checked the content: lesson, quiz, bridges, kata statement and tests. A tool or an AI session never sets it.
- Strict validation (errors instead of warnings for missing checkpoints, exercises and so on) stays tied to `reviewed`.
- Content that was marked `reviewed` without a person is treated as `draft` until it is reviewed. Switching those files back is a content change, done in its own branch.

## Consequences

- `reviewed` tells the truth again, and the count of reviewed nodes measures real progress.
- Tracks switched back to `draft` show warnings again where the validator was strict.

## Alternatives considered

- Add a third value, `validated`, for automatic checks: clearer, but the maintainer kept two values.
- Drop the status: loses the distinction entirely.
