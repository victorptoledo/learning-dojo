# D091 Version folders in language tracks

- **Status:** accepted
- **Date:** 2026-12-19
- **Area:** content

## Context

[D090](D090-one-tree-navigation-and-themes.md) named the language tracks by the language alone and announced a subfolder per LTS release, with the content planned later. Codebases at work are pinned to older releases (Java 17, Node.js 22, Python 3.11), and the phases of each track teach only the newest one. Before writing that content, the dojo needs to know where a version lives on disk, how its nodes are named, how it shows in the app and what it counts for.

## Decision

- **The phases teach the newest release.** A version folder does not repeat the track: it covers what its release added, what it lacks next to the newest one and how to move a codebase on from it.
- **Layout:** `tracks/<track>/versions/<id>/version.yaml` plus node folders (`NN-slug/`) as in a phase. `version.yaml` has `id`, `name`, `support` (`lts`, `supported`, `edition` or `standard`), `released` and an optional `support_until` (both `YYYY-MM`), `summary` and `status`. Node ids are `<track>.<version id>.<slug>`, for example `java.java21.virtual-threads`.
- **First versions** (folders only, no nodes yet): Java 8 and 11 (legacy LTS), 17, 21 and 25 (LTS); Node.js 22, 24 and 26 (LTS); Python 3.11 to 3.15 (supported upstream; 3.10 ended in October 2026); C++20 and C++23 (ISO standards) and C++26 (finished by the committee in March 2026, ISO publication pending); Rust editions 2021 and 2024. Go and TypeScript keep one version.
- **Tree:** a Versions section, first after the divider and folded. Each version folds like a phase and shows its support and end date. Sections are now Versions, Sidequests, Practice exams, Interview prep, Placement test.
- **Progress:** a version node opens when its prerequisites are done; no phase holds it back. Its XP counts for the track and its belts, and its quiz enters the spaced review. Version nodes are not part of completion, checkpoints, the Belt Exam or the placement test.
- **Validator:** version ids are unique, never a phase id (`p<n>`) nor a workspace folder (`practice`, `sidequests`, `versions`); `support_until` comes after `released`; a version has no checkpoint; a version node may need any node of the track, but no phase node may need a version node. An empty version is valid.
- **Workspace:** a version kata lives in `<track>/<version id>/<kata>`, like a phase. `dojo.code-workspace` lists a track's phases by number, then its versions as `🥋 Java 21`, then the other folders.

## Consequences

- A learner on an older release finds its differences in one place without leaving the track or splitting their progress.
- Moving the main track to a new release means adding a version folder for it, not rewriting older content.
- A version can be read in any order once its prerequisites are met, so a version node should name what it builds on.
- Content for each version still has to be planned and written; until then the section lists empty versions.

## Alternatives considered

- A full copy of the track per version (`java/21/p0` to `p5`), chosen on entry: lets a learner study an old release from scratch, but multiplies the content three to seven times and splits progress per version.
- Tagging nodes with `since: "21"` and filtering: no folder per version, and lessons would have to explain every release at once.
- Versions as extra phases: they would lock behind the earlier phases and count for the Belt Exam.
