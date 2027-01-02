# Decision records

Why the dojo is the way it is. Each record keeps its `Dxxx` number for life; numbers are never reused.
Decisions about a single track (its phases, checkpoint and sidequest themes) are listed on that track's page in [tracks/](../tracks/README.md).

Statuses: **accepted**, **superseded** (by a later record), **discarded** (dropped before or after being built), **abandoned** (agreed but not followed).

## Platform

| Id | Decision | Status | Date |
|---|---|---|---|
| [D001](D001-content-as-yaml-markdown-json-schema.md) | Content as YAML and Markdown, validated by JSON Schema | accepted | 2026-11-14 |
| [D002](D002-cargo-workspace-hexagonal-core.md) | Cargo workspace with a hexagonal core | accepted | 2026-11-14 |
| [D008](D008-personal-use-terminal-only-english.md) | Personal use, terminal only, English repository | accepted | 2026-11-14 |
| [D012](D012-solutions-in-a-separate-git-workspace.md) | Kata solutions in a separate git workspace | accepted (revised 2027-01-02) | 2026-11-14 |
| [D014](D014-vs-code-workspace-with-two-roots.md) | VS Code workspace with two roots | accepted | 2026-11-14 |
| [D087](D087-documentation-lives-in-the-repository.md) | English documentation in the repository, Portuguese notes for the maintainer | accepted | 2026-12-18 |
| [D090](D090-one-tree-navigation-and-themes.md) | One-tree navigation, tabs and colour themes | accepted | 2026-12-19 |
| [D091](D091-version-folders-in-language-tracks.md) | Version folders in language tracks | accepted | 2026-12-19 |
| [D092](D092-version-node-template-and-pinned-language-level.md) | Version node template and pinned language level | accepted | 2026-12-19 |

## AI

| Id | Decision | Status | Date |
|---|---|---|---|
| [D011](D011-local-ai-reviewer-with-ollama.md) | Local AI reviewer with Ollama | discarded | 2026-11-14 |
| [D022](D022-review-prompt-for-the-learners-ai.md) | Review prompts for the learner's own AI | accepted | 2026-11-14 |

## Method and progression

| Id | Decision | Status | Date |
|---|---|---|---|
| [D003](D003-four-track-archetypes.md) | Four track archetypes | accepted (revised 2026-12-18) | 2026-11-14 |
| [D004](D004-placement-by-phase-milestones.md) | Placement by phase milestones with a Belt Exam | accepted | 2026-11-14 |
| [D005](D005-deterministic-grading.md) | Deterministic grading; AI feedback stays outside | accepted (revised 2026-12-18) | 2026-11-14 |
| [D006](D006-shared-skill-taxonomy.md) | Shared skill taxonomy | accepted | 2026-11-14 |
| [D007](D007-pilot-two-tracks-before-scaling.md) | Pilot two tracks before scaling | abandoned | 2026-11-14 |
| [D010](D010-rosetta-bridge-chosen-by-learner.md) | Rosetta bridge chosen by the learner; full XP for confirmed skips | accepted | 2026-11-14 |
| [D013](D013-completion-by-evidence-only.md) | Completion by evidence only; phases in order | accepted | 2026-11-14 |
| [D016](D016-checkpoint-quiz-and-integration-kata.md) | A checkpoint is a quiz plus an integration kata | accepted | 2026-11-14 |
| [D017](D017-placement-and-belt-exam-rules.md) | Placement and Belt Exam rules | accepted | 2026-11-14 |
| [D018](D018-hints-with-a-cost-and-spaced-review.md) | Hints with a cost and spaced review, without AI | accepted | 2026-11-14 |
| [D019](D019-career-paths-and-recommendations.md) | Career paths and recommendations without AI | accepted | 2026-11-14 |
| [D025](D025-topic-study-and-mock-interviews.md) | Topic study and mock interviews | accepted | 2026-11-14 |
| [D029](D029-practice-katas-on-request.md) | Practice katas on request | accepted | 2026-11-16 |
| [D046](D046-variable-phases-with-a-checkpoint-each.md) | Variable phases, with a checkpoint in every phase | accepted | 2026-11-23 |
| [D047](D047-shuffled-quizzes.md) | Quizzes shuffled on every attempt | accepted | 2026-11-23 |

## Kata environments

| Id | Decision | Status | Date |
|---|---|---|---|
| [D009](D009-katas-run-in-docker.md) | Katas run in Docker from day one | accepted | 2026-11-14 |
| [D015](D015-environment-preparation-per-step.md) | Environment preparation per step | accepted | 2026-11-14 |
| [D096](D096-closed-list-of-host-programs.md) | Closed list of programs content may run on the host | accepted | 2026-12-24 |
| [D020](D020-java-runner-image.md) | Java 25 and Spring Boot 4 on the dojo-java image | accepted | 2026-11-14 |
| [D021](D021-dojo-java-library-sets-by-pom.md) | dojo-java library sets chosen by the kata pom | accepted | 2026-11-14 |
| [D023](D023-bash-katas-tested-with-bats.md) | Bash katas tested with bats on dojo-linux | accepted | 2026-11-14 |
| [D026](D026-images-for-docker-sql-python.md) | Kata images for Docker, SQL and Python | accepted | 2026-11-15 |
| [D027](D027-images-for-go-typescript-kubernetes.md) | Kata images for Go, TypeScript and Kubernetes | accepted | 2026-11-15 |

## Content rules

| Id | Decision | Status | Date |
|---|---|---|---|
| [D024](D024-bridges-in-five-languages.md) | Bridges in five source languages | accepted | 2026-11-14 |
| [D028](D028-sidequests-are-optional-projects.md) | Sidequests are optional projects | accepted | 2026-11-15 |
| [D030](D030-sidequests-unlock-by-requirements.md) | Four sidequests per track, unlocked by requirements | superseded by D089 (unlocking still applies) | 2026-11-16 |
| [D031](D031-sidequest-engine.md) | Sidequest engine, one stage at a time | accepted | 2026-11-17 |
| [D052](D052-java-checkpoints-3-and-4.md) | Java checkpoints 3 and 4 without new phases | superseded by D057 | 2026-11-25 |
| [D079](D079-katas-in-several-languages.md) | Katas in several languages | accepted | 2026-11-26 |
| [D083](D083-sidequests-never-repeat-a-kata.md) | A sidequest never repeats an existing kata | accepted | 2026-11-29 |
| [D085](D085-certification-mock-exams.md) | Certification mock exams with a pass mark | accepted | 2026-12-11 |
| [D086](D086-reviewed-means-human-reviewed.md) | `reviewed` means a person reviewed it | accepted | 2026-12-18 |
| [D088](D088-which-certifications-get-a-mock-exam.md) | Which certifications get a mock exam | accepted | 2026-12-18 |
| [D089](D089-sidequests-follow-the-track-content.md) | Sidequests follow the track's content: at least one per phase, levels are not a quota | accepted | 2026-12-19 |
| [D093](D093-portfolio-sidequests.md) | Portfolio sidequests: one per track, with an optional publish step | accepted | 2026-12-21 |

## Decisions about one track

These numbers are recorded on the track pages: D032–D045 (sidequest themes per track), D048–D051, D053–D056, D058, D060–D067, D069, D071, D072, D074 (checkpoints 3 and 4 per track), D057, D059, D068, D070, D073, D075–D077 (tracks that gained a sixth phase), D078 (AWS policy evaluator), D080–D082 and D084 (sidequests per track).

## Writing a record

Copy this template to `D<next number>-<short-slug>.md`. Keep it to one screen: the rule, not the implementation (that goes in the code, the commit or the guides).

```markdown
# Dxxx Title in a few words

- **Status:** proposed | accepted | superseded by Dyyy | discarded | abandoned
- **Date:** YYYY-MM-DD
- **Area:** platform | AI | method | kata environments | content

## Context

Up to four sentences: the problem and the constraint.

## Decision

The rule, as a short list.

## Consequences

What gets better and what it costs.

## Alternatives considered

Each option and why it was not chosen.

## Revisions

Dated changes after acceptance (optional).
```

When a record is replaced, set its status to `superseded by Dyyy`, keep its text, and link both ways. The maintainer keeps a Portuguese copy of every record in their notes ([D087](D087-documentation-lives-in-the-repository.md)); the English record wins if they differ.
