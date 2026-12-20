# D012 Kata solutions in a separate git workspace

- **Status:** accepted
- **Date:** 2026-11-14
- **Area:** platform

## Context

Katas are solved in the learner's own editor, so each needs a folder on disk.

## Decision

- Solutions live outside this repository, in the workspace folder (default `C:\dev\dojo-workspace`, configurable with `config.toml` or `--workspace`), laid out as `<track>/<phase>/<NN-kata>/`.
- The workspace is its own git repository. When a kata's tests pass and its folder changed, the dojo stages only that folder and commits `<track>/<phase>/<kata>: passed (n/n tests)` with the learner's git identity.
- The dojo never overwrites an existing kata folder and never pushes. Grading tests never live in the workspace.

## Consequences

- Solution history for free, and solutions never mix with the app code.
- Without git, the dojo only warns and carries on.

## Alternatives considered

- `~/.dojo/workspace`: hidden and without git.
- Inside this repository: mixes learner code with app code.
