# Architecture

How the dojo works today. Why it works this way is in the decision records ([adr/](adr/README.md));
the design before 2026-12-18 is archived in [archive/architecture-v2-2026-11.md](archive/architecture-v2-2026-11.md).

## Principles

1. **Content is data, the engine is code.** Tracks live in `content/` as YAML and Markdown, checked
   by JSON Schema. A new track needs no recompilation ([D001](adr/D001-content-as-yaml-markdown-json-schema.md)).
2. **Evidence before XP.** A lesson completes by its quiz, a kata by its tests. Nothing is ticked by
   hand ([D013](adr/D013-completion-by-evidence-only.md)).
3. **Deterministic grading.** Tests and linters grade. AI feedback is a prompt for the learner's own
   AI and never changes progress ([D005](adr/D005-deterministic-grading.md), [D022](adr/D022-review-prompt-for-the-learners-ai.md)).
4. **Skills are the common currency** for placement, review, careers and topic study ([D006](adr/D006-shared-skill-taxonomy.md)).
5. **Hexagonal core.** The domain has no IO; the TUI, the store and the runner are adapters ([D002](adr/D002-cargo-workspace-hexagonal-core.md)).

## Components

```text
            ┌────────────────────── dojo-app (binary: TUI + subcommands) ──────────────────────┐
            │  screens, key handling, file watcher, editor and clipboard, git auto-commit       │
            └───────┬───────────────────────┬──────────────────────┬───────────────────────────┘
                    │                       │                      │
             dojo-content              dojo-store             dojo-runner ──▶ Docker (runner-images/)
        loads and validates         SQLite progress        stages a check, runs it,
        content/ into a Catalog     (event log)            parses cargo-test output
                    │                       │                      │
                    └──────────────▶  dojo-core  ◀─────────────────┘
                         tracks, progress, quiz, placement, review, careers,
                         sidequests, interviews, exams, requirements (no IO)
```

| Crate | Main modules |
|---|---|
| `dojo-core` | `track` (catalogue model), `progress` (profile replayed from events, unlocking, XP, belts), `quiz`, `placement`, `review` (spaced review), `career`, `sidequest`, `interview`, `exam`, `requirement`, `check`, `ports` |
| `dojo-content` | `loader` (folders to `Catalog`), `manifest` (YAML structs), `schema`, `validate`, `front_matter` |
| `dojo-store` | `sqlite`, `migrations` (schema version in `PRAGMA user_version`, now 7) |
| `dojo-runner` | `docker`, `staging` (copy of solution plus hidden tests), `libtest` (result parser), `image_check` (Docker katas), `stages` (sidequests) |
| `dojo-app` | the TUI (`ui`, `tui`, `app`), one module per screen or action, and the subcommands in `main.rs` |

## Content model

```text
Track ─1:*─ Phase ─1:*─ Node        kind: lesson | kata | checkpoint
                         ├── objectives ──▶ Skill (content/skills/)
                         ├── bridges/<language>.md
                         ├── quiz.yaml
                         └── kata/ (or kata/<language>/ for variants)
Track ─1:4─ Sidequest ─1:*─ Stage
Career ─1:*─ Stage ── requires: track up to phase | skill share | any of
Exam (content/exams/) ─1:*─ Domain ─1:*─ Question
```

- Node ids are `<track>.p<N>.<slug>` and stay stable when folders are reordered.
- Phases go from `p0` to as many as the subject needs; every phase from P1 on ends with a
  `99-checkpoint` ([D046](adr/D046-variable-phases-with-a-checkpoint-each.md)).
- The full file layout and every field are in the [content guide](content-guide.md).

## Progress and storage

Progress is an append-only event log in `~/.dojo/dojo.db` (SQLite). The profile (XP, belts, streak,
node states) is rebuilt by replaying the events.

| Table | Holds |
|---|---|
| `event` | `node_completed`, `node_reset`, `node_placed_out`, `belt_exam_assigned`, `placement_revoked`, `hint_revealed`, `review_answered`, `practice_completed`, `sidequest_stage_passed` |
| `check_run` | every kata check: outcome, tests passed and total, duration |
| `quiz_attempt` | every quiz attempt: score and pass |
| `settings` | key/value: bridge language, kata language per track, target career |

Node states: locked → available → in progress → passed; placement adds placed out (provisional),
confirmed by the Belt Exam ([D017](adr/D017-placement-and-belt-exam-rules.md)). A node unlocks when
its prerequisites are done and every node of the earlier phases is done.

On first run a v1 `profile.json` is imported and renamed `profile.v1.json`.

## Checking a kata

1. The learner saves a file in the kata folder of the workspace. The TUI watches the workspace
   (`notify`) and waits until it has been quiet for 700 ms. A save made while a check runs
   is checked when that check finishes.
2. `dojo-runner` stages a copy: the learner's files plus the hidden tests, all with fresh
   modification times so build caches cannot reuse stale output.
3. The kata's image runs the copy offline, with limits (see [runner-images.md](runner-images.md)),
   and prints `cargo test` style results.
4. The runner parses the results into a `CheckReport`; the panel shows one line per failing test.
5. All tests pass: the node completes, XP is recorded, and the kata folder is committed in the
   workspace repository ([D012](adr/D012-solutions-in-a-separate-git-workspace.md)).

Sidequests check a stage together with every earlier stage, and a stage can use another image
([D031](adr/D031-sidequest-engine.md)). Docker katas build the learner's image on the host engine
([D026](adr/D026-images-for-docker-sql-python.md)).

## On the learner's machine

| What | Where |
|---|---|
| Progress | `~/.dojo/dojo.db` |
| Settings | `~/.dojo/config.toml` (optional: `workspace`, `editor`) |
| Single-instance lock | `~/.dojo/dojo.lock` |
| Solutions, lesson answers, prompts, interview answers | the workspace (`~/dojo-workspace`; on Windows, an existing `C:\dev\dojo-workspace` stays in use), its own git repository |
| Editor setup | `dojo.code-workspace` in the workspace ([D014](adr/D014-vs-code-workspace-with-two-roots.md)) |

Nothing is ever pushed. On Windows `dojo.cmd` builds the app and runs a copy of the binary, so an
open dojo never blocks the next build.

## Main features and where they live

| Feature | Key | Decision | Code |
|---|---|---|---|
| Lesson quiz, checkpoint | `Q` | [D013](adr/D013-completion-by-evidence-only.md), [D016](adr/D016-checkpoint-quiz-and-integration-kata.md), [D047](adr/D047-shuffled-quizzes.md) | `dojo-core::quiz` |
| Placement and Belt Exam | `P` | [D004](adr/D004-placement-by-phase-milestones.md), [D017](adr/D017-placement-and-belt-exam-rules.md) | `dojo-core::placement` |
| Hints | `H` | [D018](adr/D018-hints-with-a-cost-and-spaced-review.md) | `dojo-core::progress` |
| Spaced review | `R` | [D018](adr/D018-hints-with-a-cost-and-spaced-review.md) | `dojo-core::review` |
| Practice katas | `F` | [D029](adr/D029-practice-katas-on-request.md) | `dojo-app` |
| Version folders | Versions section of the tree | [D091](adr/D091-version-folders-in-language-tracks.md) | `dojo-core::track` (`TrackVersion`), `dojo-app::tree` |
| Sidequests | `S` | [D028](adr/D028-sidequests-are-optional-projects.md), [D030](adr/D030-sidequests-unlock-by-requirements.md), [D031](adr/D031-sidequest-engine.md) | `dojo-core::sidequest`, `dojo-runner::stages` |
| Portfolio publish kit | `U` | [D093](adr/D093-portfolio-sidequests.md) | `dojo-app::portfolio_kit` |
| AI review prompt, exercise self-check | `A` | [D022](adr/D022-review-prompt-for-the-learners-ai.md) | `dojo-app::ai_prompt_actions`, `dojo-app::exercise_review` |
| Bridge language | `B` | [D010](adr/D010-rosetta-bridge-chosen-by-learner.md), [D024](adr/D024-bridges-in-five-languages.md) | `dojo-app` |
| Kata language | `L` | [D079](adr/D079-katas-in-several-languages.md) | `dojo-app` |
| Careers | `G` | [D019](adr/D019-career-paths-and-recommendations.md) | `dojo-core::career` |
| Topic study | `/` | [D025](adr/D025-topic-study-and-mock-interviews.md) | `dojo-app` |
| Mock interview | `I` | [D025](adr/D025-topic-study-and-mock-interviews.md) | `dojo-core::interview` |
| Certification mock exam | `X` | [D085](adr/D085-certification-mock-exams.md) | `dojo-core::exam`, `dojo-app::exam_sim` |
| Environment check | Prepare screen, `dojo doctor` | [D015](adr/D015-environment-preparation-per-step.md) | `dojo-core::requirement` |

## Known limits

- CI runs the formatter, clippy, the tests and `content validate` (`.github/workflows/ci.yml`).
  `verify-katas` needs the runner images and runs only locally.
- `status: reviewed` is set only after a person reviews content ([D086](adr/D086-reviewed-means-human-reviewed.md)).
- Track archetypes are labels; `role` tracks do not compose nodes from other tracks ([D003](adr/D003-four-track-archetypes.md)).
- A compile error caused by the learner's code can name the hidden test file.
- Two `verify-katas` runs at once compete for Docker and give false failures.
