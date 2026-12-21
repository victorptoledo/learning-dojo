# D093 Portfolio sidequests

- **Status:** accepted
- **Date:** 2026-12-21
- **Area:** content

## Context

A review of the tracks against job roles on 2026-12-21 found that the dojo covers the theory of six roles, but leaves out what hiring weighs and no course gives: a public portfolio a recruiter can open, and work that looks like a team's (README, CI, history). Sidequests are the closest thing the dojo has to a portfolio project, but their code stays in the learner's local solutions repository, mixed with every kata, with commit messages such as `passed (6/6 tests)` and no tests of its own (the contract tests live in the dojo).

Not every sidequest makes a good public project. Some are small (N1, N2), some start from an application the learner fixes or packages, and some are hard to explain to someone who never saw the dojo.

## Decision

- **A sidequest may be marked as a portfolio project** with an optional `portfolio` block in `sidequest.yaml`: `pitch` (one sentence of at most 120 characters that opens the published README), `run` (the one command a visitor runs to see it work) and `ideas` (up to five extensions beyond the dojo, without tests).
- **Criteria.** A portfolio sidequest is N3 or N4; explains itself in one sentence; is code the learner writes, not an application they fix or package; runs outside the dojo with one command; and shows something job ads ask for. `content validate` refuses the block below N3.
- **One per track**, so every career has a showcase and nobody has to choose among ten. Docker, Kubernetes and Full-Stack have none for now: their N3 and N4 sidequests start from a provided application. 27 sidequests carry the block.
- **Publishing is optional and never graded.** After the last stage, a portfolio sidequest offers one more line, outside the stage count: publish it on your own GitHub. `U` (`P` is the placement test) generates a kit in `<workspace>/portfolio/<slug>/`, outside the sidequest folder so saving there starts no check (README, CI workflow for the sidequest's image, the contract tests, `.gitignore`, a checklist with the commands) and copies a review prompt for the README. Progress does not change.
- **The dojo stays offline.** It never calls GitHub or creates a repository: it writes files and prints the commands, and the learner runs them with their own account.
- **Honest context.** The published README says the project began as a Learning Dojo sidequest. The guide is [portfolio-guide.md](../portfolio-guide.md).

## Consequences

- The schema, the loader and the validator know the `portfolio` block; the TUI shows a `portfolio` badge and, after the last stage, the publish step.
- The published CI builds the dojo's runner images from this repository's `runner-images/` and runs the contract tests in them, so it grades the project exactly as the dojo did, with no CI template per language. It depends on this repository staying public.
- A new sidequest that meets the criteria may take the block; a track gets a second one only when its first stops fitting.
- `reference/` solutions are never in the learner's folder, and the kit does not copy them.

## Alternatives considered

- **One portfolio repository built across many sidequests**, as a single product: a strong story for one person, but it is one person's plan, not a feature every learner can use. Discarded on 2026-12-21.
- **Mark every N3 and N4 sidequest:** about 60 projects, too many to choose from, and several start from provided applications.
- **Only the badge and the guide, no kit:** smaller, but each learner would write the README and the CI from nothing, and most would not.
