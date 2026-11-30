# Learning Dojo v2 Architecture

> Status: **M0, M1 and M2a implemented** (2026-11-14): workspace, `dojo-core`, `dojo-content`, JSON Schemas, `dojo content validate`, the 29 tracks migrated as English drafts, the SQLite progress store (`dojo-store`), and kata checks in Docker (`dojo-runner`) with three Rust katas. Later milestones are still design.
> Full example content files live in [`docs/examples/`](examples/).

## 0. Decisions so far

| Topic | Decision |
|---|---|
| Audience | Personal use for now; may become published content later. No accounts, no server. |
| Interface | Terminal only (ratatui). The hexagonal core keeps a web UI possible later, but it is not planned. |
| Kata execution | Inside Docker containers from day one. |
| Second pilot track | Docker (`platform` archetype), alongside Rust (`language`). |
| Rosetta bridge | The learner picks their source language; bridges are keyed by language. |
| Placement XP | A node skipped by placement and confirmed by the belt exam grants full XP. |
| Language | All content, code, identifiers and repo docs in English. |
| AI reviewer backend | Free local model through Ollama; no paid AI. See section 8.4. |

## 1. Current state

| Aspect | Today | Problem for v2 |
|---|---|---|
| Content | 29 `track.json` files, 1–10 nodes each (~3.5 on average) | Needs 15–25 nodes; JSON is poor for long text (lessons, kata statements) |
| Model | `Node { section, prerequisites, xp, rosetta }` | No phase, checkpoint, node kind, learning objective or skill |
| Completion | `toggle_complete`: the learner ticks the kata | No evidence: nothing is tested or reviewed |
| Rosetta | `rust_way` field used by every track; always "coming from Java" | Name tied to Rust; single source language |
| Code | One crate; `AppState` mixes UI, IO and rules | Placement, runner and AI need a core testable without a terminal |
| Progress | `profile.json` with a `HashSet` of completed nodes | No attempts, scores, review history or per-skill mastery |

Kept: ratatui, folder-based loading, XP belts, global streak, the Rosetta bridge (generalised).

## 2. Principles

1. **Content is data, the engine is code.** Tracks, katas, quizzes and rubrics live in `content/` (YAML + Markdown) and are validated by JSON Schema. Adding a track needs no recompilation.
2. **Evidence before XP.** A node is completed only by passing tests, a quiz score or an approved review. The manual toggle survives only behind `--dev`.
3. **Deterministic first, AI last.** Tests and linters decide what they can; the AI judges what only a human reviewer could (readability, design, architecture) and can never contradict a measured fact.
4. **Skills are the common currency.** Every objective, question and rubric criterion points to skills in a shared taxonomy. Placement, remediation and career recommendations use the same scale.
5. **Hexagonal core.** Pure domain in `dojo-core` with ports (traits) for content, storage, execution and review. The TUI is one adapter.

## 3. Repository layout

```
learning-dojo/
├── Cargo.toml                      workspace
├── crates/
│   ├── dojo-core/                  pure domain, no IO
│   │   └── src/{track,progress,placement,mastery,scoring,recommend,ports}.rs
│   ├── dojo-content/               loads content/, validates schemas, builds the index
│   ├── dojo-store/                 SQLite (rusqlite) + profile.json migration
│   ├── dojo-runner/                runs kata checks in Docker
│   ├── dojo-review/                review pipeline: linters, structure rules, AI
│   └── dojo-app/                   `dojo` binary: TUI (ratatui) + subcommands (clap)
├── runner-images/                  Dockerfiles for each runtime (rust, docker-lint, ...)
├── content/
│   ├── schemas/                    JSON Schema per file type
│   ├── skills/                     taxonomy: core.yaml, rust.yaml, docker.yaml, ...
│   ├── careers/                    career paths
│   └── tracks/
│       └── rust/
│           ├── track.yaml          metadata, belts, phases
│           ├── placement.yaml      placement rules
│           ├── bank/               question bank (one file per phase)
│           ├── p0-first-steps/
│           │   ├── 01-install/
│           │   │   ├── node.yaml
│           │   │   └── lesson.md
│           │   └── 02-hello-world/ ...
│           ├── p1-fundamentals/
│           │   ├── 04-loops/
│           │   │   ├── node.yaml
│           │   │   ├── lesson.md
│           │   │   ├── bridges/            java.md, python.md, typescript.md ...
│           │   │   └── kata/
│           │   │       ├── README.md       statement
│           │   │       ├── starter/        what the learner gets
│           │   │       ├── tests/          visible and hidden tests
│           │   │       ├── reference/      reference solution (never copied out)
│           │   │       ├── samples/        weak solutions with expected scores (AI evals)
│           │   │       └── rubric.yaml
│           │   └── 99-checkpoint/          📋 Checkpoint 1 closes phase 1
│           ├── p2-intermediate/ ... 99-checkpoint/   📋 Checkpoint 2
│           ├── p3-advanced/ ... 99-checkpoint/      📋 Checkpoint 3
│           ├── p4-mastery/ ... 99-checkpoint/       🥋 the last phase's checkpoint is the final exam
│           └── sidequests/
│               └── terminal-calculator/
│                   ├── sidequest.yaml  level, requirements (rust:P1), stages
│                   ├── README.md       the project brief
│                   └── stages/01-arithmetic/   README.md, starter/, tests/, reference/
└── docs/
```

Naming: phase folders `p<N>-<slug>`, node folders `<order>-<slug>`, the checkpoint is always `99-checkpoint` inside the phase it closes. Node IDs are `<track>.p<N>.<slug>` (e.g. `rust.p1.loops`) and stay stable if the order changes.

On the learner's machine:

```
~/.dojo/
├── dojo.db                         progress, attempts, reviews (SQLite)
└── config.toml                     source language, AI backend, workspace path (never keys)

C:\dev\dojo-workspace\              the learner's solutions, a git repository of its own
├── README.md
├── .gitignore                      target/, node_modules/, editor folders
├── rust/p1-fundamentals/04-loops/  copy of the starter, where the learner codes
└── rust/sidequests/terminal-calculator/   one folder for every stage of a sidequest
```

The workspace lives outside the dojo repository (default `C:\dev\dojo-workspace`, changed in `config.toml` or with `--workspace`) and is its own git repository, so the solutions keep their history. The learner codes in their own editor; the TUI watches the folder (`notify`) and re-runs the checks on save; `dojo submit` sends it for review. The dojo never overwrites a kata folder that already exists, and never pushes the workspace anywhere.

**Auto-commit on pass:** when a kata's checks pass and its folder changed since the last commit, the dojo stages only that folder and commits it as `<track>/<phase>/<kata>: passed (6/6 tests)` with the learner's own git identity. Nothing outside the kata folder is touched. If the workspace is not a git repository or git is missing, the TUI shows a warning and carries on.

## 4. Track archetypes

"Primitive types and loops" does not fit AWS or System Design. Each track declares an `archetype`; all share the phase model (P0 to as many phases as the subject needs, with no fixed limit, each from P1 on closed by a checkpoint; D046), but what a phase contains and how a kata is checked differ.

| Archetype | Tracks | Phase 1 (Fundamentals) is... | Kata checked by |
|---|---|---|---|
| `language` | rust, go, java, python, typescript, cpp, nodejs, sql, dsa | types, control flow, functions, collections | language test runner inside its image (`cargo test`, `pytest`, `node --test`, `go test` ...); Data Structures & Algorithms uses Java katas in `dojo-java` whose hidden tests also time large inputs |
| `platform` | docker, kubernetes, linux, git, aws, postgresql | core commands and objects, basic configuration | verification script (Dockerfile lint + build + asserts, `kubeconform`, queries against a Postgres container, git repo state) |
| `concept` | system-design, software-architect, design-patterns, api-design, computer-science, prompt-engineering | vocabulary, mental models, trade-offs | quiz + a document (ADR, diagram, API contract) graded by rubric; code where it makes sense (System Design: Java katas of building blocks in `dojo-java`, plus a written exercise per lesson; Design Patterns: Java refactoring katas in `dojo-java` whose grading tests check behaviour plus structure through reflection and reading the sources; API Design: Spring Boot katas in `dojo-java` graded with MockMvc, and an OpenAPI linter written in plain Java with SnakeYAML) |
| `concept` | system-design, software-architect, design-patterns, api-design, computer-science, prompt-engineering | vocabulary, mental models, trade-offs | quiz + a document (ADR, diagram, API contract) graded by rubric; code where it makes sense (System Design: Java katas of building blocks in `dojo-java`, plus a written exercise per lesson; Design Patterns: Java refactoring katas in `dojo-java` whose grading tests check behaviour plus structure through reflection and reading the sources; Software Architecture: Java katas in `dojo-java` that fix a codebase's architecture and guard it with fitness functions over the dependency graph of the compiled classes, read with the JDK's Class-File API, ArchUnit-style, so no extra library is needed) |
| `role` | backend, frontend, full-stack, devops, ai-engineer, data-engineer, cyber-security, react | the minimum of each pillar | composes nodes from other tracks by skill + its own integration projects |

`role` tracks do not duplicate content: `backend` references `sql.p1.*`, `api-design.p1.*` and so on, then adds projects that tie them together.

## 5. Data model

### 5.1 Entities

```
Track 1─* Phase 1─* Node ── kind: lesson | kata | quiz | checkpoint | project
                    Node *─* Skill (through objectives)
                    Node 1─* Bridge (one per source language)
Skill (global taxonomy: core.*, rust.*, docker.*)
QuestionItem *─* Skill        (question bank: placement and checkpoints)
Rubric 1─* Criterion          (per kata; criteria carry from_phase)
Career 1─* Stage ── requires: [(track, phase) | skill >= level]
```

Example files: [`track.yaml`](examples/track.yaml), [`node-kata.yaml`](examples/node-kata.yaml), [`node-checkpoint.yaml`](examples/node-checkpoint.yaml), [`quiz.yaml`](examples/quiz.yaml), [`placement.yaml`](examples/placement.yaml), [`rubric.yaml`](examples/rubric.yaml), [`skills.yaml`](examples/skills.yaml), [`career.yaml`](examples/career.yaml), [`docker-kata.yaml`](examples/docker-kata.yaml), [`bridge-java.md`](examples/bridge-java.md), [`review-output.schema.json`](examples/review-output.schema.json).

### 5.2 Rosetta bridge by source language

The learner picks a source language at onboarding (`config.toml: bridge_from = "java"`, changeable any time). Each node keeps one bridge per source language in `bridges/<lang>.md` (front matter: `concept`, `from_way`, `native_way`, `sensei_tip`). Resolution order: the chosen language → `generic.md` (concept explained with no comparison) → no bridge tab. Missing bridges can be drafted by AI and marked `status: draft` until reviewed. The existing `rosetta` blocks migrate to `bridges/java.md`. Implemented: every track in the catalogue has bridges from `java`, `python`, `javascript` (JavaScript and TypeScript), `csharp` and `go` for every lesson, listed in each track's `bridges_available`; `B` opens a picker with the languages found in the catalogue and how many lessons of the active track each one covers, and the choice is saved in the settings. The Modern Python track has the same five bridges for every lesson; its `python.md` bridges compare with older Python habits (Python 2, `setup.py`, `typing.List`, pre-3.11 asyncio), like the Java track's "from Java 8" ones. The Go track does the same: its `go.md` bridges compare with older Go habits (GOPATH, `interface{}`, pkg/errors, `wg.Add`/`Done`, gorilla/mux, ballast allocations). The TypeScript track's `javascript.md` bridges compare with plain JavaScript.

### 5.2b Completion rules (implemented 2026-11-14)

- A lesson is completed only by passing its quiz (`quiz.yaml` next to `node.yaml`: single-choice or typed answers, typed ones compared ignoring case and spaces; `pass_percent`, default 80, rounded up). Attempts are stored (`quiz_attempt`).
- Every quiz session (lesson, checkpoint, spaced review, topic practice) and the placement test shuffle the questions and the options of each single-choice question from a clock seed, so a retry cannot be passed by remembering positions; the answer follows its option (`Quiz::shuffle`, `Question::shuffle_options`, `dojo_core::rng::SplitMix64`).
- A node is *under construction* when it lacks what a learner needs: a lesson without `lesson.md` or quiz, a kata without its exercise, a checkpoint without its phase quiz and integration kata; standalone quiz and project nodes until their engines exist. A checkpoint opens only when every other node of its phase is done and is completed when both its quiz and its kata have passed, in any order. It shows 🚧, cannot be completed, and so blocks what comes after it.
- A node unlocks when its prerequisites are done **and** every node of the earlier phases is done.
- `--dev` can tick and undo anything (locks still apply).

### 5.2c Per-step setup (implemented 2026-11-14)

- `requirements` on a track apply to every node; a node adds its own, and an entry with the same key replaces the track's. Kinds: `tool` (command, version args, `min_version`, install hint, update command), `vscode-extension`, `docker-engine`, `docker-image`. `required` defaults to true.
- Opening a node runs the checks on a background thread (once per session per node). All ready: the node opens by itself. Something missing: the Prepare screen. Required gaps block `Enter`.
- The dojo installs only what is safe to automate on request (`I`): VS Code extensions, runner images, starting Docker Desktop. Tools are installed by the learner from the hint. `U` runs update commands.
- `dojo doctor <track>` prints the same report for a whole track.

### 5.3 Node state for a learner

```
Locked ──prerequisites met──▶ Available ──opened──▶ InProgress ──passed──▶ Passed ──high score──▶ Mastered
   │                                                                  ▲
   └──placement──▶ PlacedOut(provisional) ──belt exam passed──▶ PlacedOut(confirmed)
                              └──belt exam failed──▶ back to Available, only for nodes of the weak skills
```

A prerequisite is met by `Passed | Mastered | PlacedOut`. XP: `Passed` grants the node XP, `Mastered` adds a 50% bonus, `PlacedOut(confirmed)` grants the full node XP.

### 5.4 Storage (SQLite)

| Table | Main columns |
|---|---|
| `node_progress` | `node_id`, `status`, `best_score`, `attempts`, `first_passed_at`, `updated_at` |
| `skill_mastery` | `skill_id`, `alpha`, `beta`, `updated_at` (mastery = α/(α+β)) |
| `submission` | `id`, `node_id`, `code_hash`, `tests_json`, `static_json`, `review_json`, `score`, `reviewer`, `rubric_version`, `created_at` |
| `placement_session` | `track_id`, `started_at`, `answers_json`, `result_json` |
| `event` | append-only log (xp, streak, belt); the profile is derived from it |

Implemented in M1: `settings` (key/value) and `event` (`node_completed`, `node_reset`), with schema versions tracked by `PRAGMA user_version`. The profile is rebuilt by replaying events (`Profile::replay`). `node_progress`, `skill_mastery`, `submission` and `placement_session` are added by migrations in the milestones that need them (M2, M4, M5). Completion rule: lessons can be marked as read; other kinds need evidence, except in `--dev`.

Migration: on first run each node in `profile.json`'s `track_progress` becomes `Passed` (mapped via `legacy_id` in `node.yaml`), and the file is renamed `profile.v1.json`.

## 6. Pedagogical progression

| Phase | Goal | Typical nodes | Dominant kind |
|---|---|---|---|
| P0 First Steps | install, run, understand why it exists | 2–3 | lesson + trivial kata |
| P1 Fundamentals | syntax, types, flow, functions, collections | 5–6 | short kata, tests |
| 📋 Checkpoint 1 | lock in fundamentals | 1 | quiz (10 items) + integration kata |
| P2 Intermediate | abstractions, errors, data, good practices, testing | 4–6 | medium kata with clean-code rubric |
| 📋 Checkpoint 2 | integration | 1 | quiz + 2–3 file mini project |
| P3 Advanced | performance, concurrency, patterns, architecture | 3–5 | kata with a required folder structure |
| 📋 Checkpoint 3 | integration of the advanced topics | 1 | quiz + integration kata |
| P4 Mastery | production, resilience, specialised topics | 2–4 | project with architecture review |
| 🥋 Last checkpoint | final exam of the track | 1 | quiz over the track + integration kata |

**Phases follow the subject (D046).** The table is a guide: a track may add phases after P3 (one per large block of advanced topics), as many as the amount of content calls for, and its last phase is Mastery. Every phase from P1 on ends with a checkpoint; the last one is the final exam. The validator requires a checkpoint at the end of every phase from P1 on: a warning in a draft track, an error once it is reviewed (all 30 tracks have them since 2026-11-26). Each phase from P1 on has 2–8 nodes, its checkpoint included; checkpoint XP grows with the phase (300 for P1, plus 50 per phase).

The rubric The rubric scales with the phase: in P1 the reviewer looks at naming, small functions and flow; design patterns become a criterion only from P3 (`from_phase: 3`).

## 7. Placement test

**Milestone-based per phase, adaptive within a phase, confirmed by the checkpoint.** Not full IRT/CAT, because there is no calibration data; item difficulty can be recalibrated later without changing the flow.

1. **Entry question** (self-assessment): "never used it" → start at P0, no test; "studied a bit" → test from P1; "use it at work" → test from P2.
2. **Per phase**, draw `items_per_phase` questions stratified by the phase's key skills, at medium/high difficulty for the phase. Preferred types: predict the output, fill in code, short kata. Every question has an "I don't know" option (no penalty, reduces guessing).
3. **Per-skill mastery** (Beta counts): correct `α += w`, wrong or "don't know" `β += w`, `w` from difficulty. Skills already mastered in another track (`core.*`) seed the prior.
4. **Early stop:** 2 wrong in the first 3 items of a phase ends the test there.
5. **Phase rule:**
   - score ≥ `pass` (0.8): phase likely mastered → test the next one;
   - between `partial` (0.5) and `pass`: partial → mark `PlacedOut` only for nodes whose objectives use skills with mastery ≥ 0.75, then stop;
   - below `partial`: stop; this phase is the starting point.
6. **Plan:** skipped nodes show ⏭ in the tree. The checkpoint of the last skipped phase becomes a mandatory **Belt Exam** (a practical kata, not only a quiz). Pass: skips confirmed and full XP granted. Fail: only the nodes of the failed skills go back to `Available`.

Caps: `max_items` 25, about 20 minutes. The result screen shows per phase: mastered / partial / to study, plus the estimated time saved.

```rust
pub enum PhaseVerdict { Mastered, Partial(Vec<SkillId>), NotYet }

pub struct PlacementEngine<'a> { track: &'a Track, cfg: &'a PlacementConfig, mastery: SkillMastery }

impl PlacementEngine<'_> {
    pub fn next_item(&self, phase: PhaseId, asked: &[ItemId]) -> Option<&QuestionItem>;
    pub fn record(&mut self, item: &QuestionItem, answer: Answer);
    pub fn verdict(&self, phase: PhaseId) -> PhaseVerdict;
    pub fn plan(&self) -> PlacementPlan; // PlacedOut nodes + required belt exam
}
```

Pure and deterministic (seeded draw), testable without a terminal.

**Implemented in M3+M4** (`dojo-core::placement`, `content/tracks/<track>/placement.yaml`, schema `placement.schema.json`):
- Offered with `P` only on a track the learner has not started; `Esc` records nothing, `Enter` applies the plan.
- Events `node_placed_out`, `belt_exam_assigned`, `placement_revoked` (store schema v4). A placed-out node counts as done for unlocking but gives no XP.
- Belt Exam: the checkpoint of the last fully skipped phase, or else the first checkpoint after the skipped nodes. It is never placed out, so later phases stay locked until it passes. Passing it completes every placed-out node with full XP.
- A failed Belt Exam quiz revokes only the placed-out nodes that teach a skill of a missed question (checkpoint questions declare `skills`). A failing kata revokes nothing.
- Partial phase: a node is skipped when every skill the test measured is mastered (≥ threshold); unmeasured skills are ignored.
- Not yet: short katas inside the test, cross-track priors, the 20-minute cap.

## 8. Layered code review

```
dojo submit
  │
  ├─[1] Runner      tests in a Docker container (no network, CPU/memory/time limits)   fail → test feedback + level-1 hint
  ├─[2] Static      linters, formatter, metrics in the same image                     normalised findings {tool, rule, file, line, severity}
  ├─[3] Structure   folder and dependency rules from the rubric                       e.g. domain/ must not import infra/
  ├─[4] AI review   phase-filtered rubric + findings 1–3 + code + weak skills → validated JSON
  ├─[5] Score       weighted criteria with deterministic caps
  └─[6] Mentor      failed or 2nd attempt → authored remedial kata; none → AI-generated challenge
```

### 8.1 Docker runner

- One image per runtime under `runner-images/` (`dojo-rust`, `dojo-node`, `dojo-python`, `dojo-docker` ...), built locally by `dojo runner build` and tagged with the content version. Images carry the test runner and the linters, so nothing besides Docker has to be installed on the host.
- **Every image prints its results in the `cargo test` format**, so `dojo-runner` has a single parser. `dojo-java` (JDK 25, JUnit 6) compiles `src/` and the staged grading tests with `javac`, runs the JUnit console launcher, and `DojoReport.java` turns the JUnit XML report into `test Class::method ... ok|FAILED` lines with `---- name stdout ----` failure blocks; a compile failure prints `error: the code does not compile` and the javac output. The libraries katas may use are downloaded into the image at build time by Maven, so checks run offline and never start Maven. They come in **library sets** (`/opt/dojo/lib-base`, `-web`, `-data`, `-security`, `-full`), each including the previous one, with versions from the Spring Boot BOM (Boot 4.1, JUnit 6). The check picks the set from the starters in the kata's own `pom.xml`, because Spring Boot configures whatever it finds on the classpath (Spring Security on it locks every endpoint), and that way the check sees the same libraries as the learner's IDE. Resources (`src/main/resources`) are copied next to the classes, and `javac -parameters` keeps the parameter names Spring MVC binds. A Java kata is a standard Maven project (`pom.xml`, `src/main/java`, `src/test/java`) so IDEs run its visible tests locally; its placeholder is `throw new UnsupportedOperationException("todo ...")`. `dojo-linux` (Debian 13, bash 5.2, bats-core with bats-assert, bats-support and bats-file, ShellCheck) checks bash katas: it copies the kata to `/target`, strips Windows line ends, runs `bash -n` on every `.sh` (a syntax error is the compile error), runs the staged `.bats` tests with `bats --tap`, runs `shellcheck --severity=warning` on each script, and `tap2cargo.awk` turns the TAP lines plus one `shellcheck::<script>` test per script into the same `cargo test` format. A bash kata keeps its scripts at the top of the folder and its visible tests in `tests/visible.bats`; its placeholder prints `todo: ...` on stderr and exits 1, and the converter moves that line to the front of the failure message so the TUI shows "not written yet". The Git & GitHub track reuses `dojo-linux` (the image also installs `git`): its katas are bash scripts that drive `git`, and each bats test builds a repository fixture in `$BATS_TEST_TMPDIR` (a bare repository stands in for the server when remotes are involved), runs the script and inspects the resulting log, refs, reflog and files. The tests point `GIT_CONFIG_GLOBAL` at a throwaway file with a test identity, so a check never reads or writes the learner's own Git configuration. `dojo-sql` (Debian 13, PostgreSQL 17 with its contrib modules) checks SQL katas: the cluster is created by `initdb` when the image is built, and each check starts it on a Unix socket only (no TCP, `fsync` off), creates the `dojo` database, loads the kata's `fixture/*.sql` in name order and then `dojo.sql`, a small test schema in PL/pgSQL. Test files (`tests/visible.sql` first, then the staged grading files) are lists of calls such as `dojo.query_eq(name, 'file.sql', $$VALUES ...$$, ordered => true)`, `dojo.script_eq`, `dojo.script_fails(..., '23505', ...)` and `dojo.script_ok`, with helpers `dojo.run_file` and `dojo.plan` (the EXPLAIN as text, for katas that must use an index). Each call reads the learner's file with `pg_read_file`, runs it inside a block that always ends by raising, so every test is rolled back and sees the fixture untouched, catches its errors (`users.sql failed: column "nme" does not exist (SQLSTATE 42703)`), compares rows by value as JSON arrays (so `10.5` equals `10.50`; column names are ignored) and records the outcome; `dojo.report()` prints them in the `cargo test` format. A statement timeout of 15 s per test catches runaway joins and recursions. A SQL kata keeps one `.sql` file per answer at the top of its folder and its tables in `fixture/`; its placeholder is a file with only `-- todo: ...` comments, reported as `todo: write file.sql`. `dblink` lets a test open a second session, so concurrency (for example `FOR UPDATE SKIP LOCKED`) is tested for real. The same image has a `play` command that starts the server, loads the fixture of the mounted folder and opens psql.
- `dojo-python` (python:3.15-slim on Debian 13, pytest and ruff, `KataLanguage::Python`) checks Python katas: it copies the kata to `/target`, compiles every module outside `tests/` (a `SyntaxError` is the compile error), runs `pytest` on `tests/` (the visible `test_visible.py` plus the staged grading tests) with a JUnit XML report and no cache, and `junit2cargo.py` turns each test case into a `test module::test ... ok|FAILED` line, adding one `ruff::<module>` test per module (`ruff check --isolated --select E9,F,B006,B012,B904`: syntax errors, pyflakes, mutable defaults, `return` in `finally`, `raise` without `from` in `except`). A Python kata is a small uv project: modules at the top of the folder, `pyproject.toml` with pytest as a dev dependency and `pythonpath = ["."]`, a `.gitignore` for `.venv` and caches (staging also skips `.venv`, `__pycache__`, `.pytest_cache` and `.ruff_cache`), so `uv run pytest` runs the visible tests locally. Since 2026-11-16 the image also carries FastAPI 0.162.0 (Starlette 1.9.0, Pydantic 2.14.1) and httpx 0.28.1 for `TestClient`, used by the Python task API sidequest (chosen with the user over a standard-library HTTP server). Its placeholder is `raise NotImplementedError("todo ...")`; the converter reports it as `todo ...` so the TUI shows "not written yet". The VS Code workspace recommends the Python and Ruff extensions.
- `dojo-data` (`dojo-python` plus pyarrow 26 and DuckDB 2.0, also `KataLanguage::Python`, chosen with the user on 2026-11-15 over adding the libraries to `dojo-python`) runs the Data Engineer track's Parquet kata with the same `check.sh` and `junit2cargo.py` (copied, because images are built in alphabetical order and `dojo-data` cannot start `FROM dojo-python`). Katas that need only the standard library stay on `dojo-python`.
- `dojo-k8s` (Debian 13 with bats, bats-assert and jq; kubeconform 0.8.0, kustomize 5.8.3, Helm 4.3.1 and yq 4.54.1 downloaded with pinned SHA-256 checksums in a fetch stage; `KataLanguage::Kubernetes`) checks Kubernetes katas offline, with no cluster (chosen with the user on 2026-11-15 over a kind-based live cluster, which would need privileges and minutes per check). It copies the kata to `/target`, strips Windows line ends, and renders every target named in the hidden `tests/render.txt` (`name: command`, for example `prod: kustomize build overlays/prod` or `prod: helm template ledger chart -f chart/values-prod.yaml`; without the file, the `.yaml` files at the top of the kata are one target `manifests`). A render that fails (bad YAML, a broken overlay, a template error) is the compile error. Each target is validated by `kubeconform -strict` against schemas baked into the image: the built-in kinds the track uses (`kinds.txt`, from `yannh/kubernetes-json-schema` for Kubernetes 1.36.6, strict variants, pinned commit) and the Gateway API CRDs (`crds.txt`, from `datreeio/CRDs-catalog`, pinned commit); a missing schema fails the target too. That gives one `kubeconform::<target>` test per target. The bats tests then read the rendered objects as one JSON array per target through `k8s.bash` (`obj`, `get TARGET KIND NAME FILTER`, `names`, `count`, `policy TARGET NAME`), and `policy` runs reusable jq policies from `policies.jq` that return violations: `selectors` (a controller's matchLabels are in its Pod template labels), `service_targets` (every Service selects a workload and each targetPort, by number or name, is a declared container port), `probes`, `resources`, `pinned_images`, `restricted` (the Pod Security Standards restricted profile, for the fields a manifest controls), `read_only_root`, `least_privilege` (no RBAC wildcards, no escalate, bind or impersonate, no built-in admin roles), `probe_ports` and `config_refs` (every ConfigMap and key a container reads exists). `tap2cargo.awk` (the `dojo-linux` converter with `kubeconform::` lines instead of ShellCheck, and bats stack-trace lines dropped) prints the `cargo test` format. A Kubernetes kata keeps its manifests in the kata folder (overlays and charts in subfolders); the review prompt attaches every `.yaml` file outside `tests/`, and `O` opens the top-level ones. Placeholders are `# todo:` comments; tests fail with the policy's violation message.
- `dojo-devops` (Debian 13 with bats, bats-assert, jq and ShellCheck; actionlint 1.7.12, Terraform 1.17.2, promtool from Prometheus 3.16.0 and yq 4.54.1 downloaded with pinned SHA-256 checksums in a fetch stage, plus the `hashicorp/random`, `null` and `local` providers as an unpacked filesystem mirror selected by `terraformrc`; `KataLanguage::DevOps`) checks DevOps katas offline, with no cloud account (chosen with the user on 2026-11-16 over changing `dojo-linux`, `dojo-docker` or `dojo-k8s`). It copies the kata to `/target`, drops any local `.terraform` folder and lock file, and strips Windows line ends. Each tool runs only when the kata has its files, and each result is one test: `actionlint::<workflow>` for every `.github/workflows/*.yml` (actionlint also runs ShellCheck on `run:` scripts), `shellcheck::<script>` for every `.sh` (a `bash -n` failure is the compile error), `terraform::fmt` over the learner's `.tf` files and `terraform::validate::<dir>` (`init -backend=false` from the mirror, then `validate`) for every folder with `.tf` files, one `terraform_test::<file>::<run>` per `run` block of the hidden `tests/*.tftest.hcl` (from `terraform test -verbose` output), `promtool::<file>` (`promtool check rules`) for `*.rules.yml` and `rules/*.yml`, `promtool::prometheus_yml` for a `prometheus.yml`, and `promtool_test::<file>` for each hidden `tests/*.test.yml` rule test. The bats tests then read the files through `devops.bash` (`yaml`, `wf`, `policy`, `step_index`, `tf_variables`, `tf_outputs`, `rule`), and `policy` runs workflow policies from `policies.jq` (`pinned_actions`, `explicit_permissions`, `timeouts`, `no_untrusted_in_run`). `tap2cargo.awk` prints the `cargo test` format. The review prompt attaches the workflows, `.tf`, `.tfvars`, `.yml`/`.yaml` and `.sh` files outside `tests/`; `O` opens the workflows and the top-level `.tf` files.
- `dojo-go` (golang:1.27 on Debian 13, standard library only, `KataLanguage::Go`) checks Go katas: it copies the kata to `/target`, moves the staged grading tests (`tests/*_test.go`) next to the code, since Go tests live in the package folder, runs `go build ./...` (a build error is the compile error), compiles the test binary with the **race detector** (`go test -c -race`) and hands it to `dojo-report`, a small Go program (`runner-images/go/report`) that runs it through `go tool test2json` and prints one `test TestName ... ok|FAILED` line per test and subtest (`TestX/case`), plus `go_vet` and one `gofmt::<file>` test per source file. A panic stops a Go test binary, so `dojo-report` reruns it with `-test.skip` for the tests that already have a result until every test has one; a panic message, a timeout, a `synctest` deadlock (a goroutine left blocked) and a data race (`data race: ...` with the kata's file and line) each become that test's failure message. `GOTOOLCHAIN=local` and `GOPROXY=off` keep checks offline, and the image warms its build cache (the standard library with and without `-race`, and vet facts) when it is built, so a check compiles only the kata. A Go kata is a module (`go.mod` with `go 1.27`, `module dojo/<name>`) with one package at the top of its folder; the visible tests are `<name>_test.go` and the grading tests use the external `<name>_test` package, so they only see the exported API and cannot clash with the learner's helpers. Its placeholder is `panic("todo: ...")`, reported as `todo: ...` so the TUI shows "not written yet"; review prompts and the editor skip `_test.go` files, and the VS Code workspace recommends the Go extension. Concurrency katas run their tests inside `testing/synctest` bubbles, so timing assertions are exact on a fake clock.
- `dojo-cpp` (gcc:16 on Debian 13, GoogleTest 1.16 built in the image, CMake, ccache, clang-tidy and clang-format 19, `KataLanguage::Cpp`) checks C++ katas. `check.sh` copies the kata to `/target/kata` (a `ccache` directory in the per-kata volume survives between checks), compiles every `.cpp` at the top of the folder and every staged `tests/*.cpp` with `g++ -std=c++23 -O1 -g -D_GLIBCXX_ASSERTIONS -Wall -Wextra -Wpedantic -Wshadow -Wnon-virtual-dtor -Woverloaded-virtual`, two files at a time, and links them with `libdojo_main.a` and GoogleTest. An error in a learner file is `error: the code does not compile`, one only in `tests/` is `error: the tests do not compile`, and a link failure is `error: the code does not link`. Tests run under AddressSanitizer and UndefinedBehaviorSanitizer (`-fno-sanitize-recover=all`), or under ThreadSanitizer when the grading tests hold a file `sanitize` containing `thread`; GoogleTest and the test main are built once per sanitizer. `report/dojo_main.cpp` is the test binary's `main`: a GoogleTest listener writes one record per test start and result to a file as it happens, a watchdog thread ends the binary when one test runs over 10 s, and an exception whose message starts with `todo` (the placeholder `throw std::logic_error("todo: ...")`, also seen through `EXPECT_THROW`) becomes the message `todo: ...`. `report/dojo_report.cpp` runs the binary, and when it stops in the middle of a test (a sanitizer report, a failed libstdc++ assertion, `std::terminate`, a signal or the watchdog) gives that test the reason (`AddressSanitizer: heap-use-after-free at buffer.cpp:31 in ...`, `undefined behaviour: signed integer overflow ...`, `ThreadSanitizer: data race at ...`) and reruns the binary with a `--gtest_filter` that skips every test with a result. ThreadSanitizer sometimes cannot start in the sandbox (high ASLR entropy that the default seccomp profile does not let it lower), so a run that fails with its memory-layout error before any test starts is simply retried. The leak check at exit becomes a `leak_sanitizer` test; the compiler warnings in learner files become `gcc_warnings`, and each learner `.cpp`/`.hpp`/`.h` gets `clang_format::<file>` (`--style=file:/opt/dojo/clang-format`) and `clang_tidy::<file>` (`/opt/dojo/clang-tidy`: bugprone, performance and a few Core Guidelines and modernize checks, run with `--gcc-install-dir` so clang-tidy reads GCC 16's own libstdc++). A C++ kata is a CMake project (`CMakeLists.txt` that finds or fetches GoogleTest, `.clang-format`, `.clang-tidy`, `.gitignore`) with headers and sources at the top and the visible test in `tests/visible_test.cpp`; staging and the file watcher skip `build/`, review prompts list the top-level sources, and the VS Code workspace recommends the C/C++ and CMake Tools extensions.
- `dojo-node` (node:26-trixie-slim with TypeScript 7.0, `@types/node` and zod 4 preinstalled in `/opt/dojo`, `KataLanguage::TypeScript`) checks TypeScript katas: it copies the kata to `/target`, links the preinstalled `node_modules` (when the kata's `package.json` declares `workspaces`, `link-workspaces.mjs` makes a `node_modules` folder instead, with those links plus one per workspace package under its own name, as `npm install` does; the TypeScript monorepo sidequest needs it), and `report.mjs` runs `tsc` with the image's own strict `tsconfig.dojo.json` (strict, `noEmit`, `nodenext`, `erasableSyntaxOnly`, `verbatimModuleSyntax`, `noUncheckedIndexedAccess`, `noUnusedLocals`), so a kata's `tsconfig.json` cannot loosen the checks. A type error outside `tests/*.types.ts` is the compile error. Each `// test: name` section of a `tests/*.types.ts` file is a type-level test (`types::<file>::<name>`) that passes when `tsc` reports no error inside it, which is how `Expect<Equal<A, B>>` and `@ts-expect-error` lines are graded. Then `node --test` runs `tests/**/*.test.ts` directly (Node strips the types) with `cargo-reporter.mjs`, a custom node:test reporter that writes one line per test (`<file>::<describe>::<test>`), and `report.mjs` prints everything as `cargo test` lines. A TypeScript kata is a small npm project: `.ts` modules at the top of the folder, `package.json` (`"type": "module"`, typescript and `@types/node` as dev dependencies, `npm test` runs `tsc` and `node --test`), the same `tsconfig.json` and a `.gitignore` for `node_modules` (staging already skips it). Its placeholder is `throw new Error("todo ...")`, reported as `todo ...` so the TUI shows "not written yet". The VS Code workspace recommends the TypeScript 7 extension (`typescriptteam.native-preview`).
- `dojo-aws` (python:3.15-slim on Debian 13 with pytest 9.2, ruff, cfn-lint 1.60.1, boto3 1.44.3 and moto 5.2.5, plus cfn-guard 3.2.1 downloaded with a pinned SHA-256 checksum in a fetch stage; `KataLanguage::Aws`) checks AWS katas offline, with no account and no credentials (chosen with the user on 2026-11-15 over LocalStack, which would add more than a gigabyte and a service to start per check). It copies the kata to `/target`, strips Windows line ends, and treats a file that does not parse as the compile error: Python modules must compile, `.yaml`/`.json` files must load (with cfn-lint's own parser, so `!Ref` and the other short forms are accepted) and `.guard` files must pass `cfn-guard parse-tree`. pytest then runs the visible and grading tests, which import the helpers in `/opt/dojo/dojo_aws`: `template`, `resources`, `resource`, `ref`, `getatt`, `outputs` read a template as plain dicts with intrinsic functions in their long form; `guard(rules, data)` runs `cfn-guard validate` and returns `rule: Resource: message` lines; `dojo_aws.iam` is the dojo's own policy evaluator (`Request`, `evaluate`, `validate`), which follows the documented IAM evaluation logic for identity, resource, trust, boundary, session, SCP and RCP policies (explicit deny first, every organization level must allow, both sides across accounts, trust policies always required for `sts:AssumeRole`, service principals have no identity policies), with the condition operators, set prefixes, `IfExists`, `Null` and policy variables; what it does not model (ACLs, KMS grants, endpoint policies, the boundary exceptions for user and session principals) is written in its docstring, and `selftest/test_iam.py` runs during `docker build` so an image with broken semantics is never produced. `dojo_aws.stack.Stack(template, parameters)` (added on 2026-11-23 for the sidequests) reads a template as a deployed stack: parameter defaults and overrides, conditions, `Fn::If` and `AWS::NoValue`, the common intrinsics (`Ref`, `GetAtt`, `Sub`, `Join`, `Select`, `Split`, `GetAZs`, `Cidr`, `FindInMap`...) resolved to made-up names and the services' ARN formats, so a policy inside a template goes straight to the evaluator; `selftest/test_stack.py` runs during the build too. boto3 code runs against moto's in-memory AWS inside the test process; the check script exports fake credentials and the container has no network. `report.py` (the `dojo-python` converter) adds one `cfn-lint::<file>` test per CloudFormation or SAM template (errors and warnings fail; SAM is expanded offline) and one `ruff::<module>` test per Python module, and prints the `cargo test` format. An AWS kata keeps templates, policies, Guard rules and modules at the top of its folder (fixtures for Guard katas live under `tests/fixtures`); the review prompt attaches every `.yaml`, `.yml`, `.json`, `.guard` and `.py` file outside `tests/`, and `O` opens the top-level ones. Placeholders are `# todo:` comments, `Todo...` statement ids or `NotImplementedError("todo ...")`.
- `dojo-web` (node:26-trixie-slim with playwright-core and its headless Chromium shell, axe-core and html-validate preinstalled in `/opt/dojo`, `KataLanguage::Web`) checks Frontend katas, written in plain HTML, CSS and JavaScript modules. It copies the kata to `/target`, links the preinstalled `node_modules`, and `report.mjs` runs `tests/**/*.test.js` with `node --test`, one file at a time (`--test-concurrency=1`, each file drives one browser and the container has few pids), through the same kind of `cargo-reporter.mjs` as `dojo-node`. The tests import the image's `dojo-web` helper: `openSite()` serves the kata folder on 127.0.0.1 inside the no-network container (with fake API routes and the headers of a Netlify-style `_headers` file) and starts one Chromium for the file; `site.open(path, { width, colorScheme, storage, clock })` gives a fresh browser context per test (closed after it), with Playwright's fake clock paused after load when asked; `assertAccessible` runs axe-core (WCAG 2.2 A/AA and best practices) through `page.evaluate`, so it also works under the page's own CSP; `assertValidHtml` runs html-validate's recommended rules minus pure formatting ones; `box` and `computed` measure layout. A page that throws `todo ...` while loading fails at once with that message, and a `todo` thrown inside `page.evaluate` is unwrapped by the reporter, so the TUI shows "not written yet". `serve` (`docker run --rm -p 8080:8080 -v "${PWD}:/work" dojo-web serve`) starts the same server on the host so a learner can look at a kata in their own browser. Review prompts and the editor take the kata's `.html`, `.css` and `.js` files.
- Each check runs `docker run --rm --network none --cpus 2 --memory 1g --pids-limit 256` with the workspace mounted read-only and a throwaway volume for build output (e.g. Cargo `target/`, cached per kata so re-runs are fast). Hidden tests are copied in at run time, never into the learner's workspace.
- The container writes a JSON result to stdout (test cases, linter findings, metrics); the runner parses it into `CheckReport`.
- **Docker track katas** need a Docker engine to build images. They use a separate, explicit profile: the runner builds the learner's image on the host engine with a kata-specific tag, runs `hadolint` and the kata's asserts (image size, user not root, layers, healthcheck, exposed ports) in a container, and removes everything afterwards. No privileged containers, no mounting the Docker socket into learner code. **Implemented in M6** (`crates/dojo-runner/src/image_check.rs`, chosen with the user on 2026-11-15): a kata with `image: dojo-docker` (`KataLanguage::Docker`) is checked in four steps. (1) `docker build --network none --progress plain` of the kata folder under a throwaway tag `dojo-check-<pid>-<nanos>:kata`; only `FROM` images are pulled, `RUN` steps get no network, and a failed build is the kata's "does not compile" (`error: the image does not build` plus the last 40 lines of the build log). (2) Facts for the grader go to a temporary folder mounted read-only at `/facts`: `image.json` (`docker image inspect`), `history.jsonl`, `files.txt` (every path in the image, read by streaming `docker export` through a small tar header parser, `tar_list.rs`), `commands/<name>.{out,err,status}` for each line `name: args...` of the kata's hidden `tests/commands.txt` and then of each `tests/*.commands.txt` (each a `docker run --rm IMAGE args` with a 30 s cap), then the image is started once and `container.json` and `logs.txt` are saved after it settles (stopped, health check decided, or 2 s without a health check; at most 60 s for a health check). (3) The `dojo-docker` image (Debian 13, bats with bats-assert, jq, curl, `docker-compose` 2.26 used only for `config`, and hadolint 2.15 copied from its image) runs `check.sh`: hadolint (`--disable-ignore-pragma`, failure threshold `warning`) on the `Dockerfile` and `docker-compose config --format json` on `compose.yaml` become one test each (`hadolint::Dockerfile`, `compose::compose_yaml`), the visible and grading `.bats` files run with the helpers in `facts.bash` (`image_jq`, `image_user`, `image_size_mb`, `image_has_path`, `image_history`, `cmd_out`, `container_health`, `container_logs`, `http_get`, `compose_jq` ...), and `tap2cargo.awk` prints the `cargo test` format. While the learner's container is still running, the grader joins its network namespace (`--network container:<name>`), so tests reach its ports on `localhost` and nothing else; otherwise it runs with `--network none`. (4) A drop guard removes the container and the image whatever happened; the build cache stays, so re-checks only rebuild changed layers. Learner containers run with `--network none --cpus 1 --memory 256m --pids-limit 128 --cap-drop ALL --security-opt=no-new-privileges`; the grader keeps the usual sandbox limits. A kata without a `Dockerfile` (a `compose.yaml` only) skips steps 1, 2 and 4. Katas use Go web services with the standard library only, so they build offline; base images are `golang:1.27-alpine`, `alpine:3.24` and `gcr.io/distroless/static-debian13:nonroot`. `dojo content verify-katas --track docker` checks one track.
- If Docker is not running, the TUI says so and offers quizzes/lessons only.
- **Implemented in M2a:** the check runs on a staged copy (solution + grading tests) whose files all get a fresh modification time. Copies keep the original times and the build cache volume is shared between checks of a kata, so without this an older file could look up to date and reuse a stale binary (found by `verify-katas`: starters were "passing" with the reference's build). Limits: `--network none --cpus 2 --memory 1g --pids-limit 256 --cap-drop ALL --security-opt=no-new-privileges`, user `dojo` (uid 10001), kill on `timeout_secs`. The output of stable `cargo test` is parsed (no JSON test format on stable). `#[should_panic]` tests count like the others, under their plain name (libtest prints `name - should panic ... ok`); one that did not panic gets libtest's `test did not panic as expected` note as its message.
- Known gap: when a solution breaks the build of a grading test, the compiler message names the hidden test file and shows the offending line. Starters therefore ship compilable stubs (`todo!()`) for everything the grading tests use.

### 8.2 Static tools per language (run inside the image)

| Language | Lint / format | Metrics |
|---|---|---|
| Rust | `clippy -D warnings`, `rustfmt --check` | function length, nesting (via `syn`) |
| TypeScript/Node/React | `tsc --noEmit`, `eslint` | cyclomatic complexity (eslint rule) |
| Python | `ruff`, `mypy` | `ruff` C901 |
| Go | `go vet`, `golangci-lint` | `gocyclo` |
| Java | `javac -Xlint`, Checkstyle/PMD | PMD |
| C++ | `clang-tidy`, `clang-format` | `lizard` |
| SQL / Docker / K8s | `sqlfluff`, `hadolint`, `kubeconform` | — |

### 8.3 Scoring

- Tests are a **gate**: without 100% of the required tests there is no pass (the review can still run to teach).
- Final score = weighted sum of rubric criteria (level 0–3 each, weights from `rubric.yaml`).
- **Deterministic caps:** the rubric links findings to criteria. Any clippy warning caps `idioms` at 1; a layer-dependency violation caps `structure` at 0. The AI cannot score above a cap.
- Pass and mastery thresholds come from `node.yaml` (e.g. `pass: 70`, `mastered: 85`).

### 8.4 AI reviewer

Port: `trait Reviewer { fn review(&self, req: ReviewRequest) -> Result<ReviewReport>; }`. Every adapter receives the same prompt and must return JSON matching [`review-output.schema.json`](examples/review-output.schema.json).

**Chosen backend: a local model through Ollama** (free, offline, code never leaves the machine).

| Adapter | How it works | Status |
|---|---|---|
| `LocalReviewer` | HTTP to Ollama at `http://localhost:11434/api/chat`, with the review JSON Schema passed in `format` (structured output) and `temperature: 0` | **default**, built in M5 |
| `OfflineReviewer` | no AI: layers 1–3 only; criteria without measurable signals are left unscored | fallback when Ollama is not running |
| `ClaudeCodeReviewer` / `ApiReviewer` | Claude via the `claude` CLI or the Anthropic API | not planned; the port keeps them possible if the dojo is shared |

Local model setup:
- Target hardware: RTX 4060 Ti 8 GB, 31 GB RAM. A 7–8B code model at 4-bit quantisation fits fully in VRAM; 14B models spill into RAM and get much slower. The model name lives in `config.toml` (`[review] model = "..."`), so it can change without code changes.
- Ollama runs either natively or as a container (`ollama/ollama` with GPU access), consistent with the Docker runner. The reviewer only needs the HTTP endpoint.
- The GPU is shared with other workloads (video renders). If Ollama is busy or slow, the review waits with a timeout and falls back to `OfflineReviewer` without blocking the test result.
- Model choice is made by evals, not by taste: candidates run against the kata `reference/` and `samples/`, and the best agreement within an acceptable time per review wins.

What a small local model is trusted with, and what it is not:
- **Trusted:** naming, function size and cohesion, readability, error-handling style, explaining test failures, hints, short practice challenges.
- **Weighted down:** design patterns and architecture criteria (P3/P4). Their score leans on the deterministic structure rules (required paths, forbidden imports); the model's level for those criteria is shown as advice and capped at 2 unless a rule confirms it.
- Small models hallucinate more, so the evidence check (below) matters even more: any issue without a matching `file:line` quote is dropped.

Common rules:
- **Prompt order (stable first):** role and fixed rules → kata rubric → statement → deterministic findings → learner code → short history (weak skills, previous attempts). Keep it short; small models lose track of long prompts, so only the phase-relevant rubric criteria are sent.
- **Reviewer rules:** never hand over the solution; every critique points to `file:line` and quotes the code; respect the phase (do not demand what the rubric does not yet require); separate strengths from improvements; feedback in English.
- **Anti-hallucination:** the app checks every piece of evidence. A missing line or a quote that does not match the file → the issue is dropped and logged.
- **Cache:** key `(code hash, rubric version, reviewer + model)`. Re-submitting identical code costs nothing.
- **Privacy:** with the local reviewer no code leaves the machine. If a remote adapter is ever added, it needs explicit consent and keys from environment variables only, never written to `dojo.db` or `config.toml`.
- **Evals:** each kata has `reference/` (expected high) and `samples/` (weak solutions with expected levels per criterion). `dojo review eval rust` measures agreement before any prompt, model or adapter change is accepted.

### 8.5 Mentoring

- **Hint ladder**, three levels on request: (1) a question pointing the way, (2) the concept and where it shows up in the code, (3) a partial skeleton without the solution.
- **Remediation:** when struggle is detected (a failed attempt, 2+ attempts, or a criterion at level ≤ 1), the mentor offers an authored remedial kata (`remedial` in `node.yaml`); if none exists, the AI generates a short challenge targeting the weak skill. It goes to a "Practice" queue and earns practice XP, not track XP.
- Generated challenges are flagged `generated` and never count towards checkpoints, because their tests are not reviewed.

**Implemented in M7a, without AI** (`dojo-core::review`, `Profile::request_hint`, `kata.hints` in `node.yaml`):
- Up to three hints per kata, opened one at a time with `H` and shown in the kata panel. Each hint opened before the kata is completed costs 10% of its XP (checkpoints included); after completion they are free. The XP stored with a completion is the XP actually earned, and belts use it.
- Spaced review instead of remedial katas: every question of a completed lesson or checkpoint becomes a card due 1, 3, 7, 21 and 60 days later. A right answer moves it one step, a miss sends it back to the first step (due the next day). `R` opens up to 8 due questions of the active track, lowest step first. Each right answer gives 5 practice XP, kept apart from track XP; a review counts as training for the streak.
- Events `hint_revealed` and `review_answered` (store schema v5). `Esc` leaves a review without recording it.
- Not yet: AI-generated challenges.

**Practice katas, implemented on 2026-11-16** (`remedial` in `node.yaml`, `practice_actions.rs`; decision D029):
- A kata or checkpoint node can list practice katas under `remedial`: each has an `id` (a slug), `title`, `summary`, `skills` (a subset of the node's skills, the validator warns otherwise) and a `kata` laid out like the node's own, under `remedial/<id>/`. Its full id is `<node id>.practice.<id>`.
- They open **only on request**: `F` on the node creates `<workspace>/<track>/practice/<phase>-<node slug>-<id>/` from the starter and opens it; the next `F` opens the first one not passed yet. Saving a file there checks it like any kata. The trigger is the learner's, not a detector: checks run on every save, so failed checks say nothing about being stuck.
- A pass gives 25 practice XP once (event `practice_completed`, store schema v6), counts for the streak and commits the folder. It never completes, unlocks or changes the node, and never counts towards belts.
- `content verify-katas` checks practice katas too (reference passes, starter fails); the VS Code workspace hides `remedial/*/reference`, `tests` and `starter` like the kata ones.
- Pilot: the Rust track has one practice kata for each of its seven katas (checkpoints included).

**Review prompts without an AI integration** (`review_prompt.rs`, `ai_prompt_actions.rs`, `clipboard.rs`; decision D022):
- Every ready lesson has one written `exercise` in `node.yaml`: a `task` and 2–6 `criteria` (the validator warns when it is missing).
- `A` on a lesson creates `<workspace>/<track>/<phase>/<slug>/ANSWER.md` from a template and opens it; once there is text below the marker, `A` builds the prompt with the task, criteria and answer.
- `A` on a started kata builds a code-review prompt with the statement, the last check result and the source files to attach (`src/**/*.rs`, or `src/main/**/*.java`).
- The prompt is saved to `<workspace>/.dojo/prompts/<node_id>.md` and copied to the clipboard with the platform command (`clip`, `pbcopy`, `wl-copy`/`xclip`). The learner pastes it into any AI chat. The dojo never calls an AI and the review never changes progress or XP.

### 8.6 Studying a topic and mock interviews

- **Study a topic** (`/`, `topic_study.rs`): every skill taught by a ready node is a topic, per track. The search matches skill titles and ids and the titles and summaries of the nodes. An open topic lists its lessons, katas and checkpoints (✓ done, ○ available, 📖 study only); Enter jumps to the node, switching track. A practice quiz (`Q`) mixes up to 12 questions of the topic's nodes. Nothing here changes progress (decision D025).
- **Practice in locked phases:** the quiz of a lesson or checkpoint in a phase not reached yet opens as a practice quiz (`QuizSession::practice`): its result is shown and never recorded. Katas could already be done out of order; a check outside the unlocked phases still completes nothing.
- **Mock interviews** (`I`, `interview_sim.rs`, `content/tracks/<track>/interview.yaml`, schema `interview.schema.json`): each complete track has 20 interview questions (junior, mid and senior) with the key points of a strong answer and a follow-up, written in our own words from the topics public interview guides report as common (the `sources` list). A session asks 8 questions of the chosen level, starting at a place that changes daily; the learner reveals the key points and rates the answer (covered, partly, missed); the summary lists the questions to study with a lesson for each. In a topic, `I` interviews on that topic, falling back to the lessons' written exercises when the bank has fewer than three questions. `P` copies the interview as a prompt for an AI interviewer that asks follow-ups and grades against the key points. When the questions are chosen, the dojo writes an answers file to `<workspace>/.dojo/interviews/<track>-<time>.md` with a marked place under each question; `W` opens it, and `E` builds an evaluation prompt with each question, its key points, the learner's written answer (or "no written answer") and self-rating, asking the AI for a grade per question, a short model answer, where the self-rating was off, the level shown and the three topics to study first.

### 8.7 Sidequests

**Implemented on 2026-11-16** (decisions D028 and D030; `dojo-core/src/sidequest.rs`, `sidequest_actions.rs`, `sidequest_view.rs`, `dojo-runner/src/stages.rs`). Optional projects, four per track (N1–N4), built in stages and graded by contract tests. The Rust, Java, Python, Go, TypeScript, Modern C++, Spring Boot, SQL, Docker, Linux, Node.js, React Developer, PostgreSQL, Git & GitHub, Kubernetes, AWS Cloud Architecture, DevOps & Cloud, System Design and Data Structures & Algorithms tracks have theirs. Data Engineer has the first cross-track sidequest (D080, 2026-11-29), the daily sales pipeline: its N1 asks for `data-engineer:P1`, `python:P1` and `sql:P1`, and its stages run on two images. Backend has the second (D081), the URL shortener in production: its N4 asks for `backend:P4`, `go:P2`, `docker:P2` and `kubernetes:P2`, and its five stages run on three images. Cyber Security has the third (D082), the secrets scanner: its N2 asks for `cyber-security:P2`, `python:P1`, `linux:P1` and `git:P1`, with three stages on `dojo-python` and the last on `dojo-linux`. Prompt Engineering has its N1, the prompt kit (2026-11-29, single track on `dojo-python`), the first of the per-track wave for the tracks that had none, AI Engineer its N1, the ticket classifier, Computer Science its N1, the circuit simulator (both on the same image), Frontend its N1, the printable resume (`dojo-web`), API Design its N1, the route linter, and Software Architect its N1, the dependency analyzer (both plain Java on `dojo-java`). The other tracks show none yet.

- **Layout:** `content/tracks/<track>/sidequests/<slug>/` with `sidequest.yaml` (schema `sidequest.schema.json`), the brief `README.md`, and one folder per stage, `stages/NN-<stage id>/`, holding `README.md` (the stage statement), `tests/` (contract tests), `reference/` and an optional `starter/` (the first stage must have one: the build manifest and an empty entry point). Ids are `<track>.sidequest.<slug>` and `<sidequest id>.<stage id>`.
- **Unlocking:** `requires` lists `track:P<n>`: the main track first, at the sidequest's level or a later phase (a track may have more phases than sidequest levels), and the other tracks at most that level (the validator checks it, and that each requirement has nodes). `P<n>` (any phase number) = the checkpoint of phase `p<n>` is completed, or, while that phase has no checkpoint yet, every node of the phases up to it (so `P4` of a track ending at `p4` is the whole track). A phase with no nodes is never met. It uses `Profile::is_completed`, so placed-out nodes count only after the Belt Exam turns them into completions. A locked sidequest lists what is missing ("Checkpoint 1 of Linux"); doing N1 is never needed for N2.
- **Stages one at a time, in one folder:** `<workspace>/<track>/sidequests/<slug>/`. `Enter` on the `S` screen creates it from the first starter; each passed stage adds the next stage's starter files (never overwriting the learner's) and rewrites `README.md` with the brief and the stages opened so far. Later stages stay hidden, in the workspace and in VS Code (`**/sidequests/*/stages` and `**/sidequest.yaml` are excluded).
- **Checks:** saving a file checks the open stage with the tests of **every stage up to it** (`Sidequest::check_plan`), so a later stage cannot break an earlier one. Stages may name another image (`runner` per stage); stages that share an image run together from one merged tests folder, and the reports are combined (`CheckReport::combine`, worst outcome wins). The pilot uses `dojo-devops` for the CI workflow and alert rule of the Rust LRU cache, and `dojo-sql` for the PostgreSQL schema of the Java task queue; the Python and Go sidequests stay on their track's image. The Data Engineer daily sales pipeline is the first whose stages hand work from one image to another: stage 1 runs on `dojo-python` and stages 2 and 3 on `dojo-sql`, so from stage 2 on every check is two runs. The Backend URL shortener in production goes through three: stages 1 and 2 on `dojo-go`, stage 3 on the `dojo-docker` profile and stages 4 and 5 on `dojo-k8s`, so its last stage builds and starts the image and renders the manifests on every check. The build cache is the one of the first stage's kata.
- **Rewards:** a passed stage gives 30 sidequest XP once (event `sidequest_stage_passed`, store schema v7), counts for the streak and commits the folder; all stages passed earns the sidequest's badge (🏅, derived from the passed stages). Sidequest XP is shown apart (⚔ in the header) and never counts towards belts, completions or unlocking.
- **`content verify-katas`** checks every stage twice with the tests of every stage up to it: the folder a correct learner has when the stage opens (earlier references plus the starters) must fail, and the same folder with the stage's reference must pass. `--only <text>` limits the run to the katas and sidequests whose id contains the text.
- **Contract tests** check behaviour through a published surface: Rust sidequests run the binary (`CARGO_BIN_EXE_<name>`) or use the library API the stage README gives; Java sidequests call one entry point or the few contract types the starter declares; Python sidequests import a module (`main(argv)`, `create_app(db_path)`, or the functions of the slow pipeline, whose stages add time or memory budgets); Go sidequests call `Run(args, stdout, stderr)` or the package's documented API from an external test package. TypeScript sidequests import the module's exported functions and types, and grade the types themselves with `tests/*.types.ts` (`Expect<Equal<A, B>>`, `@ts-expect-error`); the monorepo one imports each workspace package by its name. Node.js sidequests run on the same `dojo-node` image with real resources: the folder mirror calls `main(argv, io)` on folders built in a temporary directory (times set with `utimes`, files made unreadable with `chmod`, an update proven atomic by its new inode); the polls API and the ingestion service listen on a random port and are called with `fetch` and raw `node:http` requests, whose races open every request before sending the bodies and whose uploads stall when the server stops reading (backpressure), with the app's clock passed in as `now`; the durable queue reopens its journal, is killed with `SIGKILL` in a child process and runs CPU-bound, crashing and never-ending handlers on the learner's worker threads; the ingestion service is scraped through `/metrics` and, in its last stage, its `main.ts` runs as a real process that gets `SIGTERM`. C++ sidequests include the header the starter declares (`matrix.hpp`, `config.hpp`, `expr.hpp`) and test it with GoogleTest under the sanitizers; the HTTP server one talks to the running server over a socket. Spring Boot sidequests test the HTTP API with MockMvc and spring-security-test in `dojo-java` (the library set comes from the first stage's `pom.xml`, so it is fixed for the whole sidequest); the load tests start the real server on a random port and fire concurrent requests with `java.net.http`, a `@Primary` test `Clock` replaces the application's, `@SpringBootTest(properties = ...)` proves settings are read from configuration, Hibernate statistics count SQL statements, and the wallet restarts the application on a file H2 database to prove the data is persisted. SQL sidequests run on `dojo-sql` like the katas: each file is one query or script, compared through the `dojo` test helpers; the fast catalog also measures each query against a buffer budget with `EXPLAIN (ANALYZE, BUFFERS)` (tests that change data work on a temporary copy, so the visibility map stays intact), and the seat booking loads the learner's files once, committed, and races real sessions against each other with `dblink`. PostgreSQL sidequests use the same image and helpers: the price book, the job queue and the ledger load the learner's files once, committed, and race real sessions with `dblink` (the price book also counts HOT updates in `pg_stat_xact_user_tables`, the job queue keeps a claim within a buffer budget over 200,000 done jobs, and the ledger forces its deferred constraint triggers with `SET CONSTRAINTS ALL IMMEDIATE`, commits for real in a session, cleans up in a session with `session_replication_role = replica` because the ledger refuses deletes, runs the month-end `CALL` that commits in batches and counts its transactions by `xmin`, and switches to the customer role with `SET LOCAL ROLE`); the property search loads `indexes.sql` once, runs `VACUUM ANALYZE`, and measures each search against a buffer budget over a generated portal of 100,000 listings and a million price rows (GIN, trigrams, GiST nearest-first without a sort, and BRIN with the table's indexes capped at 256 kB). Docker sidequests run on the `dojo-docker` profile like the katas: the learner's folder is built on the host engine and started once, and bats tests read the image configuration, its file list and history, the output of `docker run IMAGE args` (each stage adds a `tests/<stage>.commands.txt`, read after `tests/commands.txt`, because stages cannot share a test file) and the HTTP endpoints; the order stack reads `compose.yaml` through `docker compose config` without starting the stack, and the release image checks its no-shell runtime through the program's own `-preflight` report (PID, user, writable folders, CA certificates, time zones). The learner's container is removed with its anonymous volumes. Linux sidequests run the learner's bash script in `dojo-linux` with bats, on folders, job files, system images (`--root DIR`) or unit files the tests build in a temporary directory; they check its output, exit status, the files on disk (contents, inodes, modes) and which processes are still alive, send `SIGTERM` to scripts started in the background, and wrap every run in `timeout` so a script that does not detach fails one test instead of hanging the check. React sidequests render the component with Testing Library in `dojo-react` and use it as a person would: fields and buttons found by their labels and roles, the keyboard, the address bar and Back button, and the live regions a screen reader hears; the APIs are props, faked by the tests with answers they release in any order or make fail. The help desk counts row renders through a `renderLog.ts` the stage adds, as the render budget kata does. The tests compare DOM elements only through helpers (`expectFocus`, `expectAbsent`), because a failing `assert.equal` on two nodes inspects the whole jsdom document and runs out of memory; and the help desk renders and clicks inside an async `act` and fails the calls a test leaves unanswered, because React 19 does not retry a render that suspended inside a sync `act` and ties later transitions to an async action still running. Git sidequests run the learner's bash script on the same `dojo-linux` image, on repositories the tests build with chosen authors, dates, merges, tags and packs; they compare the output with what Git itself says (`log`, `blame`, `diff`, `ls-tree`, `fsck`) and inspect the result with plumbing: refs, tag objects, which commit ids changed after a rewrite, which objects are left in `.git`. The history surgeon is graded on what a rewrite must keep (authors, dates, messages, merges, annotated tags, the ids of untouched commits). The mini-git runs behind a `git` the tests put first in `PATH`, which lets through only the plumbing each command may use and records every call and what is sent to `cat-file --batch`, so the tree diff is proven not to open unchanged subtrees. Kubernetes sidequests run on `dojo-k8s` like the katas, with no cluster: the manifests are rendered (plain YAML, `kustomize build`, `helm template`), validated by kubeconform against the Kubernetes 1.36 schemas and checked by bats over the rendered objects. Only one stage may own `tests/render.txt`, so later stages render their own targets (other overlays, other value sets) from `tests/helpers.sh` into the same folder; the chart is also graded on the values it must reject (the schema, `required` and `fail` messages), on its release notes from `helm install --dry-run=client` and on `helm lint --strict`. The production shop simulates traffic through its NetworkPolicies in jq (namespace and Pod selectors, named ports, `ipBlock` with `except`, both the client's egress and the server's ingress), counts the disruptions a budget allows at the HPA minimum, adds up requests at the HPA maximum plus a rollout surge against the ResourceQuota, and asks the deployer Role what it can do. React sidequests render the component with Testing Library in `dojo-react` and use it as a person would: fields and buttons found by their labels and roles, the keyboard, the address bar and Back button, and the live regions a screen reader hears; the APIs are props, faked by the tests with answers they release in any order or make fail. The help desk counts row renders through a `renderLog.ts` the stage adds, as the render budget kata does. The tests compare DOM elements only through helpers (`expectFocus`, `expectAbsent`), because a failing `assert.equal` on two nodes inspects the whole jsdom document and runs out of memory; and the help desk renders and clicks inside an async `act` and fails the calls a test leaves unanswered, because React 19 does not retry a render that suspended inside a sync `act` and ties later transitions to an async action still running. AWS sidequests run on `dojo-aws` with no account, like the katas: cfn-lint validates each template, and the tests read it as a deployed stack through `dojo_aws.stack.Stack`, which evaluates parameters and conditions (resources whose condition is false disappear, `Fn::If` picks its branch) and resolves the intrinsics to made-up but realistic names and ARNs (account `111122223333`, region `eu-west-1`, stack `dojo`); the network is checked once per environment and with two VPC blocks, following each subnet's routes and running packets through its network ACL rule by rule. Bucket, key, topic, trust and role policies are resolved the same way and run through the dojo's IAM evaluator with a matrix of allowed and denied requests. Python code runs against moto with every request recorded (`provide-client-params` on the default session): the publish script is held to one listing and batches of 1,000 deletions, and the sign-ups handler is called with HTTP API payload 2.0 events, its transactions read through `CancellationReasons` and its clock injected through a module-level `now()`. The SAM template's routes are matched against the handler by calling it, and the production stack's cfn-guard rules are run on the learner's own template and on fixtures that each break exactly one rule; its cost estimate is checked with other parameters, prices and template sizes. DevOps sidequests run on `dojo-devops` and grade the learner's scripts by running them on a copy of the repository, next to the image's own checks (actionlint, ShellCheck, `terraform fmt`/`validate`/`test`, `promtool`): the CI toolbox runs `ci.sh` on scripts and bats tests the tests break on purpose and executes the `ci-ok` gate script with several `RESULTS`; the release pipeline builds archives twice in different folders, modes and times and compares their SHA-256, tampers with releases for `verify.sh`, and runs the release and promotion workflows' `run:` steps with a small runner (expressions filled in from a table, a fake `gh` that serves artifacts and records `release create`, a fake `git`); the SLO generator's output is checked with `promtool test rules` on synthetic traffic (values compared as `round(x * 1e6)`, since promtool has no tolerance), the dashboard's queries are turned into recording rules and evaluated the same way, the committed generated files must equal a fresh generation, and `relabel_configs` go through a jq simulator of `keep`/`drop`/`replace`; the canary controller runs behind a fake `kubectl` (objects as JSON, JSON and merge patches, `scale`, `set image`, a kubeconfig check), a scripted `promq` and a `sleep` that records and can hold, is caught mid-rollout in its own process group and killed with `SIGKILL` to prove it resumes, holds a `flock` and honours `abort`, and finally renders its per-environment policy with `terraform apply` (local provider) and runs the deploy workflow's steps with `GITHUB_ENV` carried between them. System Design sidequests run on `dojo-java` against the contract interfaces the starter declares, with test doubles that count every round trip (a store and a ticket server for the URL shortener, cache nodes and a database for the sharded cache) and a clock moved by hand: the shortener and the sharded cache also race threads on the real code (exact token buckets, coalesced misses held open by latches, load shedding with loads in flight), the event broker is a single-threaded broker whose crashes are consumers that stop calling it (and an `Error` the handler throws), and the Raft node is a pure state machine driven by a deterministic cluster simulator in the tests that ticks, partitions, drops, crashes and restarts nodes from their storage, and checks election safety and state machine safety after every tick (including a seeded chaos run). The Data Engineer daily sales pipeline joins two images through a file format: its Python stage calls `main(["clean", raw, out])` on raw till exports the tests write (reasons per line, exit codes, a 20% rejects gate, identical bytes on a rerun), and its SQL stages never run the Python (there is none on `dojo-sql`): they bring clean files of their own, in the stage 1 format, under `tests/data/`, and `COPY` them into the learner's `staging_orders` from `current_setting('dojo.dir')` before running `load.sql` (a re-sent day replaces itself) and the report queries. The Backend URL shortener in production tests its Go package through `httptest` from an external test package (`Open(dataFile, baseURL)`, the HTTP API, a restart on the same file, a half-written last line, `/metrics` after concurrent redirects under the race detector); its image stage builds the learner's `Dockerfile` with no network on the Docker track's base images (`golang:1.27-alpine`, `scratch`), waits for the `-healthcheck` probe to report healthy and calls `POST /links` and the redirect with `curl` from the grader; its manifest stages render `k8s/` (stage 4 owns `tests/render.txt`), and the last one runs the namespace's ingress NetworkPolicies through a small jq simulator (matchLabels selectors, namespace and Pod peers, ports by number or name). The Cyber Security secrets scanner calls `main(["scan", ...])` on folders the tests write, with fake keys built at run time (`tests/fakes.py`) so the repository never holds one, and stdin replaced for `--stdin-name`; its hook stage runs real `git commit` calls on `dojo-linux` with the learner's `pre-commit.sh` installed in `.git/hooks` and a bash stand-in `secretscan` first in `PATH` (there is no Python on `dojo-linux`) that speaks the stage 3 command line and records each call and the content it read, so the tests prove the index is scanned rather than the working tree and that a broken or missing scanner blocks the commit. The Prompt Engineering prompt kit writes `.prompt` files (a `---` header, `## system|user|assistant` sections) and `partials/*.md` in a temporary folder, and checks every problem text `load` and `Library` report, the `xml` filter, and that `Template.fit` drops the last items of the last declared list variable until the `ceil(len / 4)` token estimate fits the budget; no model is called. The AI Engineer ticket classifier takes the model as a plain function `model(prompt) -> str`, and the tests pass scripted fakes that count calls or raise; they check the label parsing, the single retry, the fallback and the cache, then exact precision, recall, F1 and confusion numbers on a small dataset, and the eval command's gate against a baseline it writes itself. The Computer Science circuit simulator parses text netlists, checks every problem text and evaluates circuits on every input combination; `to_nand` is graded by the learner's own `equivalent` and by the gate kinds, and the timing stage by the depths and critical path of ripple-carry adders the tests generate. The Frontend printable resume runs on `dojo-web` like the katas (landmarks, headings and `time` elements through Playwright locators, axe-core and html-validate, boxes measured at 320 to 1600px), and its print stage calls `page.emulateMedia({ media: "print" })` to read the print styles (`::after` content, `break-inside`, colours) and `page.pdf({ preferCSSPageSize: true })` to count the A4 pages. The API Design route linter is plain Java 25 with JUnit on `dojo-java`: the tests compare `Finding.toString()` lines for routes written inline (the stage 1 tests keep only the stage 1 rules, so the later rules do not break them) and run `LintCommand.run` on files and a `.apilint` config in a `@TempDir`. The Software Architect dependency analyzer is graded the same way: exact `ModuleMetrics` records (Ca, Ce, instability, abstractness, distance rounded to 3 decimals), the strongly connected components as sorted groups, the Stable Dependencies violations and the layer violations as exact strings. ata Structures & Algorithms sidequests run on `dojo-java` and call the public methods of the classes the starter declares (`TextBuffer`, `Scheduler` and `Planner`, `SpellChecker`, `OrderedIndex` and `Table`), comparing them with slow models written in the tests (a `StringBuilder`, list scans, minute-by-minute timelines, the full edit-distance table, every split by recursion, a `TreeMap`); their costs are graded by measurement inside the 256 MB heap of the container: time limits sized so that the naive structure fails (a `StringBuilder` edited before two megabytes of text, undo by snapshots, a search that copies the buffer, rooms scanned one by one, bookings collected and sorted, occurrences expanded, a distance computed word by word), a counting `Comparator` that holds the ordered index to `3·log2(n) + 10` comparisons on random and sorted keys, and a counting `RowStore` that caps the rows a query may read (none when every predicate is indexed). The in-memory database also walks the learner's objects by reflection and fails on a JDK sorted collection or a `BitSet`, and its timed loops check their own deadline, so a thread left behind by a timeout stops and frees the heap for the tests after it. D Design is left to the learner and to the AI review prompt.

## 9. Careers and next steps

- **Paths** in `content/careers/*.yaml`: stages with requirements such as "track X up to phase N" or "skill Y ≥ 0.8". Examples: *Backend → Microservices Architect*, *Backend → DevOps/Cloud*, *Developer → AI Engineer*.
- **When a phase, checkpoint or track is finished**, the completion screen shows what was mastered, progress on each career path the track feeds, and the top 3 recommendations.
- **Recommendation** (pure, in `dojo-core`):

```
score(candidate) = 0.35·target_career_gap + 0.25·weak_skill_reinforcement
                 + 0.20·declared_interest + 0.10·momentum − 0.10·difficulty_jump
```

  Candidates: available nodes in the current track + entry nodes of other tracks whose skill prerequisites are met. The learner picks a target career and interests at onboarding; both are editable.

**Implemented in M7b** (`dojo-core::career`, `content/careers/*.yaml`, schema `career.schema.json`):
- Requirements: `{ track, phase }` (every node up to that phase completed), `{ skill, min }` (that share of the catalog's nodes teaching the skill completed) and `{ any_of: [...] }`. Content not written yet counts as 0, never as done; placed-out nodes count once the Belt Exam confirms them.
- A stage's progress is the mean of its requirements; the current stage is the first one not finished.
- No onboarding: `G` opens the career screen, where Enter sets or clears the target career (stored in settings). "Declared interest" is replaced by "on the active track".
- Score as above, with `career_gap` = 1 when the node teaches a skill the current stage needs and 0.5 when only its track is needed; `weak_skill` = a skill whose last review answer was wrong; `momentum` = the track is started; `difficulty_jump` = how far the node's difficulty is above the mean of the completed nodes of its track. Candidates are the open nodes of every track.
- The career screen shows the 3 best; passing a checkpoint points at the first one.
- Four paths so far: Rust Systems Engineer, Backend to Microservices Architect, Backend to DevOps and Cloud, Developer to AI Engineer.

## 10. Terminal UI

```
┌ 🦀 Rust · Green Belt · 1,240 XP · 🔥 12 · bridge: Java ────────────────────────┐
│ P0 ██████████ 3/3   P1 ███████░░░ 4/6   P2 ░░░░░░░░░░ 0/5   P3 🔒   P4 🔒          │
├──────────────────────────────┬─────────────────────────────────────────────────┤
│ ▾ P0 First Steps          ✓  │ [Lesson] [Bridge] [Kata] [Review] [History]      │
│ ▾ P1 Fundamentals            │                                                 │
│     ✓ Primitive types        │  Loops: loop, while and for                      │
│     ✓ Control flow           │  Objectives: ...                                 │
│     ◐ Loops            ← ●   │  Workspace: dojo-workspace/rust/p1/04-loops      │
ustp1│  Workspace: ~/.dojo/workspace/rust/p1/04-loops   │4-lo │
│     ○ Functions              │  Tests: 4/6 ✓  (saved 3 s ago · docker)          │
│     📋 Checkpoint 1          │                                                 │
│ ▸ P2 Intermediate         ⏭  │  [s] submit  [h] hint  [o] open folder           │
└──────────────────────────────┴─────────────────────────────────────────────────┘
```

- Icons: 🔒 locked · ○ available · ◐ in progress · ✓ passed · ★ mastered · ⏭ placed out · 📋 checkpoint.
- Screens: track selector grouped by category with progress %; placement wizard; review (findings navigable by file:line, level per criterion); career map; settings (source language, AI backend).
- One instance at a time: `~/.dojo/dojo.lock` holds the PID and start time; a second launch offers to close the first (two instances would both watch the workspace and run every check and commit twice). On Windows, `dojo.cmd` builds and runs a copy of the binary so an open Dojo never blocks the build.
- Kata panel order (after user testing on 2026-11-14): numbered steps, then the last check with one line per failing test (its panic message; `todo!` shown as "not written yet"), then the statement. Creating a kata folder does not trigger a check (3 s quiet period).
- Subcommands: `dojo`, `dojo placement <track>`, `dojo check`, `dojo submit`, `dojo hint`, `dojo runner build`, `dojo content validate`, `dojo review eval <track>`.

## 11. Content volume

29 tracks × ~20 nodes ≈ 580 nodes, ~350 katas with tests, ~2,000 questions. This is the bottleneck, not the code.

- **Pilot first:** Rust and Docker complete, to validate schema, runner, placement and reviewer on two archetypes before scaling.
- **Authoring pipeline:** AI draft → `dojo content validate` → CI checks (reference passes, starter fails, every cited skill exists, unique IDs, each phase has its checkpoint) → human review sets `status: reviewed`. Only `reviewed` content shows outside dev mode.
- **`role` tracks by composition** cut roughly a third of the writing.
- Since the dojo may become published content, sources are original (roadmap.sh is only a topic map, not copied text).

## 12. Roadmap

| Milestone | Delivery | Done when |
|---|---|---|
| M0 | Cargo workspace, `dojo-core` and `dojo-content` with schema v2 | all 29 current tracks migrated to phases (each node placed in the phase it belongs to, as English drafts) and validating — **done 2026-11-14** |
| M1 | `dojo-store` (SQLite) + `profile.json` migration + tree TUI | old progress preserved; manual toggle behind `--dev` — **done 2026-11-14** (tree TUI landed in M0; learners may still mark lessons as read) |
| M2 | Docker runner + Rust pilot track (20 nodes) | `dojo check` runs tests in a container with file watching — **M2a done 2026-11-14** (runner, workspace, auto-commit, watch, 3 Rust katas); M2b: the rest of the Rust track |
| M3 | Checkpoints and quiz engine | Rust checkpoints 1 and 2 working |
| M4 | Placement | Rust placement produces a plan and a belt exam |
| M5 | Layered review + `LocalReviewer` (Ollama) + `OfflineReviewer` + evals | local model chosen by Rust eval agreement and review time |
| M6 | Docker pilot track + Docker-specific runner profile | Docker track complete end to end — **done 2026-11-15** (25 nodes, 9 katas on the `dojo-docker` profile, Checkpoints 1 and 2, placement bank, interview bank) |
| M7 | Mentoring, careers, recommendations | completion screen with paths and next steps |
| M8 | Content scale-up | remaining tracks, by archetype |

## 13. Open questions

None at the moment. Resolved 2026-11-14: the AI reviewer is a free local model through Ollama (section 8.4). Which model is chosen in M5 by running the evals.
