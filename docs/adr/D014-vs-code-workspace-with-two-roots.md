# D014 VS Code workspace with two roots

- **Status:** accepted
- **Date:** 2026-11-14
- **Area:** platform

## Context

Lessons and solutions were mixed in one folder, and IntelliJ cannot show two folders as roots of one window in a simple way.

## Decision

VS Code is the default editor. The dojo generates `dojo.code-workspace` in the workspace with two roots: **Lessons** (`content/tracks`, with answers, grading tests and manifests hidden) and **Solutions** (the workspace). It is regenerated on start and when a kata is created, and opened with `.\dojo vscode`.

## Consequences

- Solutions stay clean; the course sits beside them in the same window.
- IntelliJ still works through the `editor` setting, without the two roots.

## Alternatives considered

- Stay on IntelliJ with lessons copied next to katas.
- A second IntelliJ root through generated `.idea` files: fragile.

## Revisions

- 2026-12-19: [D090](D090-one-tree-navigation-and-themes.md) adds one root per started phase between Solutions and Lessons. Solutions stays first, so tasks still run there.
