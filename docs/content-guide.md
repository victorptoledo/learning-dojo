# Content guide

How to write and change tracks, lessons, katas, checkpoints, sidequests and exams. The fastest
start is to copy a complete track whose katas use the same image as yours, then run the two
checks at the end of this page until they are clean.

## Rules that apply to everything

- **English, original text.** roadmap.sh is a map of topics, never a source of text. Interview and
  exam questions are our own wording; sources are listed in the file ([D008](adr/D008-personal-use-terminal-only-english.md)).
- **Evidence for every node.** A lesson needs its document and quiz, a kata its tests, a checkpoint
  its quiz and integration kata. A node missing them shows as under construction and blocks the
  track ([D013](adr/D013-completion-by-evidence-only.md)).
- **Skills.** Every objective, question and requirement points to skills in `content/skills/`
  ([D006](adr/D006-shared-skill-taxonomy.md)).
- **Status.** New and changed content is `status: draft`. Only a person who has read and checked it
  sets `reviewed`; a tool or an AI session never does ([D086](adr/D086-reviewed-means-human-reviewed.md)).
  A `reviewed` track turns validator warnings into errors.
- **Vary answer positions.** Quizzes are shuffled at run time ([D047](adr/D047-shuffled-quizzes.md)),
  but write the right answer in different positions anyway. `content validate` prints a note when
  60% or more of a track's answers share one.

## Layout

```text
content/
├── schemas/                 JSON Schema for every file type below
├── skills/<namespace>.yaml  the skill taxonomy (rust.yaml, core.yaml, ...)
├── careers/<id>.yaml        career paths
├── exams/<id>.yaml          certification mock exams
└── tracks/<track>/
    ├── track.yaml           id, name, archetype, category, status, bridges_available, belts, phases, requirements
    ├── placement.yaml       placement test: entry question, per-phase rules, question bank
    ├── interview.yaml       20+ interview questions with key points and follow-ups
    ├── p<N>-<slug>/         one folder per phase, from p0
    │   ├── <NN>-<slug>/     one folder per node: node.yaml, lesson.md, quiz.yaml, bridges/, kata/
    │   └── 99-checkpoint/   closes the phase (every phase from p1 on)
    ├── versions/<id>/       version.yaml and node folders, one per release (D091)
    └── sidequests/<slug>/   sidequest.yaml, README.md, stages/<NN>-<id>/
```

Node ids are `<track>.p<N>.<slug>` (for example `java.p1.modern-syntax`), or
`<track>.<version>.<slug>` in a version folder (for example `java.java21.virtual-threads`). Folder
numbers only set the order; ids stay the same when nodes move.

## Track (`track.yaml`)

- `archetype`: `language`, `platform`, `concept` or `role` ([D003](adr/D003-four-track-archetypes.md)).
- `phases`: `p0` to as many as the subject needs, each with `dir`, `title` and `goal`; 3 to 7 nodes
  per phase, checkpoint included ([D046](adr/D046-variable-phases-with-a-checkpoint-each.md)).
- `belts`: XP thresholds; the last belt must come after the final exam.
- `requirements`: tools, VS Code extensions and images the Prepare screen checks; tools and extensions must be on the closed list in `dojo-core::requirement` ([D096](adr/D096-closed-list-of-host-programs.md))
  ([D015](adr/D015-environment-preparation-per-step.md)). Nodes can add or replace them.
- `bridges_available`: the five source languages ([D024](adr/D024-bridges-in-five-languages.md)).
- A `platform` track teaches one supported release and names it in its description (for
  example PostgreSQL 19, Kubernetes 1.38), with the runner image pinned to the same release.
  Check the currency of every platform track twice a year: when a new major release is out,
  update the description, the documentation links, the image and the facts that changed
  (defaults, removed settings, new commands), and say "since N" for features newer than the
  release before.

## Lesson node

`node.yaml` with `kind: lesson`, `objectives` (each with skills), `prerequisites`, `difficulty`,
`estimated_minutes`, `xp`, and:

- `lesson.md`: the document. End it with "Further reading" from reliable sources (official docs,
  man pages, well-known books).
- `quiz.yaml`: questions with `prompt`, `options`, `answer` (index from 0) and `explanation`; typed
  answers are compared ignoring case and spaces. Pass mark 80% by default (`pass_percent`).
- `bridges/<language>.md` for `java`, `python`, `javascript`, `csharp` and `go`, with front matter
  `from`, `status`, `concept`, `from_way`, `native_way`, `sensei_tip` and a table of equivalents.
  `generic.md` is the fallback ([D010](adr/D010-rosetta-bridge-chosen-by-learner.md)).
- `exercise`: a written task and 2 to 6 criteria, used by the AI review prompt (`A`)
  ([D022](adr/D022-review-prompt-for-the-learners-ai.md)). The criteria are shown only after
  the learner writes an answer, as the self-check list, so write each one as a point a reader
  can verify in the answer (not as a hint).

## Kata node

`node.yaml` with `kind: kata` and a `kata` block: `statement`, `starter`, `tests`, `reference`,
`runner: { image, timeout_secs }` and up to three `hints` (a guiding question, the concept, a partial
skeleton; [D018](adr/D018-hints-with-a-cost-and-spaced-review.md)).

```text
kata/
├── README.md     the statement
├── starter/      what the learner gets: compiles, with `todo` markers and a visible test
├── tests/        hidden grading tests, copied in only at check time
└── reference/    a solution that passes every test (never shown in the workspace)
```

- The starter must **fail** and the reference must **pass**: `verify-katas` checks both.
- Stub everything the grading tests call, so a learner's compile error does not expose test names.
- Optional `remedial` katas on the same skills, opened with `F` ([D029](adr/D029-practice-katas-on-request.md)).
- **Several languages:** `kata: { primary, variants: { java, python, javascript, csharp, go } }`, each
  a full kata in `kata/<language>/` with the same number of hints, plus a `naive/` solution that
  works but ignores the design. Tests that check design have `structure` in their name; the naive
  version must fail only those ([D079](adr/D079-katas-in-several-languages.md)).
- The image determines the test framework: see [runner-images.md](runner-images.md).

## Checkpoint

`99-checkpoint/node.yaml` with `kind: checkpoint`, `closes_phase`, a phase `quiz` (8 questions, 80%)
and an integration `kata` ([D016](adr/D016-checkpoint-quiz-and-integration-kata.md)). XP is 300 in
P1 and 50 more per phase. The last phase's checkpoint is the final exam: its quiz covers the advanced
phases and its kata is a small integration project. Quiz questions of a checkpoint declare their
skills, which the Belt Exam uses.

## Placement and interviews

- `placement.yaml`: an entry question, per-phase `items_per_phase`, `pass` and `partial`, early stop,
  `max_items` (25) and a bank separate from the lesson quizzes ([D004](adr/D004-placement-by-phase-milestones.md)).
- `interview.yaml`: questions by level (junior, mid, senior), each with `key_points` and a follow-up,
  and the public guides used for topics in `sources` ([D025](adr/D025-topic-study-and-mock-interviews.md)).

## Version folder

`versions/<id>/version.yaml` with `id` (letters and digits, such as `java21`, `py312`, `cpp20`,
`edition2024`), `name`, `support` (`lts`, `supported`, `edition` or `standard`), `released` and an
optional `support_until` (`YYYY-MM`), `summary` and `status`
([D091](adr/D091-version-folders-in-language-tracks.md)).

- The phases teach the newest release. A version covers what its release added, what it lacks next to
  the newest one and how to move on from it; it does not repeat the track.
- Its nodes are lessons and katas laid out as in a phase, with no checkpoint. They may need any node
  of the track; no phase node may need them.
- Version nodes give track XP and enter the spaced review, but are not part of completion, the Belt
  Exam or the placement test. An empty version is valid while its content is planned.
- Template ([D092](adr/D092-version-node-template-and-pinned-language-level.md)): an older
  release has `whats-new`, `missing`, one kata and `upgrade-to-<next>`; the release the track teaches
  has `whats-new` and a kata. Lessons have a quiz and an exercise but no bridges. `java/versions/java21`
  is the complete example.
- A version kata pins its release where the image can enforce it: in Java, `maven.compiler.release`
  in the kata's `pom.xml` makes `dojo-java` compile with `--release`; in Rust, `edition` in
  `Cargo.toml`; in Python, `requires-python = ">=3.N"` in `pyproject.toml` sets ruff's
  `--target-version` (syntax only); in C++, `set(CMAKE_CXX_STANDARD NN)` in `CMakeLists.txt` sets
  `dojo-cpp`'s `-std=c++NN`. Node.js has no pin: tests whose names contain `structure` forbid the
  newer APIs instead.

## Sidequest

`sidequests/<slug>/sidequest.yaml` with `level` (1 to 4), `requires` (for example
`["java:P4", "design-patterns:P1"]`, meaning those checkpoints are complete), `skills`, `runner` and
`stages`. Each stage folder has a statement, contract tests, a reference and an optional starter.

- Contract tests check visible behaviour (HTTP, CLI output, files), not internal structure
  ([D028](adr/D028-sidequests-are-optional-projects.md)).
- Each stage is checked with the tests of all earlier stages ([D031](adr/D031-sidequest-engine.md)).
- Level N asks for P<N> of the main track or a later phase; other tracks for an equal or lower phase ([D030](adr/D030-sidequests-unlock-by-requirements.md)).
- Every phase from P1 on has at least one sidequest whose first requirement is that phase, and a central block of the track that no sidequest integrates may get an extra one. Levels say difficulty and stage count (3, 4, 4, 5), not a quota: a track may have two sidequests of one level ([D089](adr/D089-sidequests-follow-the-track-content.md)). `content validate` warns about an uncovered phase.
- A theme must not repeat an existing kata or checkpoint of the track ([D083](adr/D083-sidequests-never-repeat-a-kata.md)).
- One N3 or N4 sidequest per track may carry a `portfolio` block (`pitch` of at most 120
  characters, `run`, optional `ideas`): code the learner writes, explained in one sentence and
  runnable outside the dojo with one command. It unlocks the optional publish step after the
  last stage ([D093](adr/D093-portfolio-sidequests.md), [portfolio-guide.md](portfolio-guide.md)).

## Certification mock exam

`content/exams/<id>.yaml`: `duration_minutes`, `questions_per_exam`, `pass_score` (the official pass mark on a 0 to 1000 scale),
weighted `domains` from the official study guide, and four-option questions with an explanation
each. Explanations must not refer to options by letter, since options are shuffled
([D085](adr/D085-certification-mock-exams.md)).
Which certifications get an exam, and when one is removed, is in [D088](adr/D088-which-certifications-get-a-mock-exam.md).
The correct option should not be the longest one by habit: keep the four options of similar length.

## Careers

`content/careers/<id>.yaml`: stages whose requirements are a track up to a phase, a share of a
skill's nodes, or one of several; plus `next_paths` ([D019](adr/D019-career-paths-and-recommendations.md)).

## Checking your work

```bash
.\dojo content validate --strict                      # schemas, ids, skills, completeness
.\dojo content verify-katas --track <id>              # reference passes, starter fails, every variant and stage
python docs/tracks/generate.py .                      # refresh the track pages in docs/tracks/
```

Run one `verify-katas` at a time: two runs compete for Docker and report false failures.

## Recording a decision

A choice that changes the project as a whole (a new image, a new rule for every track, a new
feature) gets a decision record in [adr/](adr/README.md). A choice about one track (its phases,
checkpoint themes, sidequest themes) goes in the "Design decisions" list of that track's page
generator ([`docs/tracks/generate.py`](tracks/generate.py)) and in the commit message.
