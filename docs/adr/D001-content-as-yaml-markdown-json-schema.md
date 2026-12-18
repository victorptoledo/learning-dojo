# D001 Content as YAML and Markdown, validated by JSON Schema

- **Status:** accepted
- **Date:** 2026-11-14
- **Area:** platform

## Context

Version 1 kept each track in one `track.json`. With 15 to 25 nodes per track, long lessons, kata statements, question banks and rubrics, JSON became unreadable for long text.

## Decision

- Content lives in `content/`: manifests in YAML (`track.yaml`, `node.yaml`, `placement.yaml`, `sidequest.yaml`, exams), long text in Markdown (`lesson.md`, kata `README.md`).
- Every manifest type has a JSON Schema in `content/schemas/`.
- `dojo content validate` checks schemas, unique ids, that cited skills exist and that each phase has its checkpoint. `dojo content verify-katas` checks that every reference solution passes and every starter fails.
- Content carries `status: draft | reviewed` (meaning defined in [D086](D086-reviewed-means-human-reviewed.md)).

## Consequences

- A new track needs no recompilation, and content is reviewed as a diff.
- YAML is parsed with `serde_norway`, a community fork of the unmaintained `serde_yaml`: a small maintenance risk.
- Validation runs locally only. There is no CI yet, so nothing stops an invalid commit from reaching `main`.

## Alternatives considered

- Keep JSON: poor for long text.
- TOML: good in Rust, worse for nested lists.
- A database: loses review by diff.

## Revisions

- 2026-12-18: the original text said "CI checks" the content; no CI exists. Adding one is in the backlog.
