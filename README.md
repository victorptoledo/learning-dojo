# 🥋 Learning Dojo

**Learning Dojo** is a learning platform that runs in your terminal. It turns the
[roadmap.sh](https://roadmap.sh/) catalogue into structured tracks with written lessons, quizzes and
hands-on coding exercises (*katas*). Your code is checked by real tests inside Docker. You earn XP and
belts, keep a daily streak, and only move on when you have shown that you know the material.

It is written in Rust with [`ratatui`](https://ratatui.rs/) and works offline. No account, no
cloud, no built-in AI. When an AI review helps, the dojo writes a ready-made prompt for the AI chat
of your choice.

```text
┌ 🐧 Linux · Green Belt · 820 XP · 🔥 5 ─────────────────────────────────────────────┐
│ ▾ P1 Fundamentals        4/7 │ Permission Audit: Find and Fix Risky Modes          │
│   ✓ The Shell and the FHS    │ Report world-writable, setuid and setgid files...   │
│   ✓ Files, Links and Inodes  │ 👉 What to do                                       │
│   ✓ Streams and Pipes        │ 1. Press [O] to open the kata folder.               │
│   ◐ Permission Audit         │ 2. Edit the .sh scripts...                          │
│   🔒 Checkpoint 1            │ ✗ 9/12 tests passed                                 │
└──────────────────────────────┴─────────────────────────────────────────────────────┘
```

## What you get

- **Tracks in phases.** Each track goes from First Steps through Fundamentals, Intermediate and as
  many Advanced phases as the subject needs, to Mastery. Phases open in order, and every phase from
  Fundamentals on ends with a **checkpoint**: a quiz plus an integration kata. The last one is the
  track's final exam.
- **Lessons.** Each lesson has a document, a quiz you must pass and a written exercise, plus a
  "Further reading" list of reliable sources (official docs, man pages, well-known books and wikis).
- **Katas.** You write real code in your editor; saving a file runs the hidden tests in a sandboxed
  Docker container. When every test passes, the kata is completed and your solution is committed to
  your own git repository.
- **Rosetta bridges.** Every lesson explains its ideas from a language you already know: Java,
  Python, JavaScript/TypeScript, C# or Go. In subjects that are not about one language (Design
  Patterns, System Design, Data Structures & Algorithms, Software Architecture, API Design,
  Backend and most of Computer Science so far) the katas come in those five languages too: the dojo opens the one of your
  bridge language, `L` switches it, and solving any of them completes the kata once ([D079](docs/adr/D079-katas-in-several-languages.md)).
- **Placement test.** If you already know part of a track, a short adaptive test lets you skip
  ahead. A Belt Exam then confirms the skip.
- **Mentoring without AI.** Kata hints that cost a little XP, practice katas on the same skills
  when you want more drill (Rust for now), spaced review of past quiz questions, and career paths
  that recommend your next step.
- **Sidequests.** Optional projects built from an almost empty folder, at least one for every
  phase of each of the 32 tracks, from N1 to N4 in difficulty, plus extras where a central block
  of a track needs a project of its own (PostgreSQL operations, web application security, Git
  team work, an internal platform with disaster recovery). Three of them are cross-track, and their stages run on different images: the Data Engineer daily sales
  pipeline (cleaned in Python, loaded and reported in PostgreSQL), the Backend URL shortener
  in production (a Go service, its Docker image, then Kubernetes manifests) and the Cyber
  Security secrets scanner (a Python scanner and the Git pre-commit hook in bash that calls it). Each unlocks on its own once you reach the checkpoints or phases it asks for,
  even of other tracks, and opens one stage at a time; contract tests check what your program
  does, not how you wrote it. Every stage gives sidequest XP and the last one a badge, never a
  belt.
- **Study a topic.** Search every track for a subject that came up at work, open its lessons and
  katas (even in phases you have not reached, as practice) and take a quiz on it.
- **Mock technical interviews.** 20+ interview questions per track, from junior to senior. You
  answer, reveal what a strong answer covers and rate yourself, then get a list of what to study.
  The dojo can also turn your written answers into a prompt for an AI to evaluate.
- **Written exercises with a self-check.** `A` on a lesson opens `ANSWER.md`. Once you have
  written your answer, `A` again shows what a good answer covers, point by point, and you rate
  your answer against each one; the points you missed become what to add.
- **AI review prompts.** For any kata or lesson exercise, `A` (or `P` in the self-check) copies a
  review prompt to the clipboard. It is feedback only and never changes your progress.

### Tracks

All 32 tracks are complete, with 944 nodes (lessons, katas and checkpoints) and 401 katas between them:

| Track | Teaches | Nodes | Katas | Katas run in |
| :--- | :--- | ---: | ---: | :--- |
| Rust | Rust 2024 edition | 34 | 14 | `dojo-rust` (cargo test) |
| Java | Java 25 | 32 | 13 | `dojo-java` (JUnit 6) |
| Python | Python 3.15 | 32 | 12 | `dojo-python` (pytest, ruff; FastAPI for a sidequest and the final exam) |
| Go | Go 1.27 | 32 | 13 | `dojo-go` (go test -race, go vet, gofmt) |
| TypeScript | TypeScript 7 on Node.js 26 | 30 | 14 | `dojo-node` (tsc, node:test) |
| Node.js | Node.js 26 backends in TypeScript | 29 | 12 | `dojo-node` (tsc, node:test; real servers, workers and child processes) |
| C++ | C++23 on GCC 16 | 33 | 14 | `dojo-cpp` (GoogleTest under the sanitizers, clang-tidy, clang-format) |
| Spring Boot | Boot 4.1 on Java 25 | 29 | 12 | `dojo-java` (MockMvc, JPA on H2, Spring Security, Actuator and cache) |
| React Developer | React 19 with TypeScript | 29 | 11 | `dojo-react` (tsc, Testing Library in jsdom) |
| Linux | Debian 13, bash 5.2 | 26 | 11 | `dojo-linux` (bats, ShellCheck) |
| Git & GitHub | Git from the object model to rescues | 29 | 12 | `dojo-linux` (bash scripts that drive `git`) |
| Docker & Containers | images, Compose, production | 27 | 11 | your Docker engine + `dojo-docker` (hadolint, bats) |
| Kubernetes | Kubernetes 1.36, Kustomize, Helm | 28 | 10 | `dojo-k8s` (kubeconform, bats; no cluster) |
| AWS Cloud Architecture | IAM, VPC, EC2, S3, CloudFormation, serverless, containers, security, cost | 29 | 12 | `dojo-aws` (cfn-lint, cfn-guard, IAM policy evaluator, moto; no AWS account) |
| SQL & Relational Databases | standard SQL on PostgreSQL 19 | 30 | 12 | `dojo-sql` (a throwaway PostgreSQL 19) |
| PostgreSQL | PostgreSQL 19 internals and operations | 27 | 11 | `dojo-sql` (other sessions opened with dblink for lock katas) |
| System Design | building blocks of large systems | 27 | 13 | `dojo-java`, `dojo-python`, `dojo-node`, `dojo-dotnet`, `dojo-go` (five languages) |
| Data Structures & Algorithms | structures, techniques, interview problems | 33 | 16 | `dojo-java`, `dojo-python`, `dojo-node`, `dojo-dotnet`, `dojo-go` (five languages, with time limits on large inputs) |
| Design Patterns | principles and patterns, with katas in Java, Python, TypeScript, C# and Go | 28 | 13 | `dojo-java`, `dojo-python`, `dojo-node`, `dojo-dotnet` (.NET 10, xUnit), `dojo-go` (refactoring katas in five languages) |
| API Design | HTTP, REST, errors, evolution, contracts | 30 | 12 | `dojo-java`, `dojo-python`, `dojo-node`, `dojo-dotnet`, `dojo-go` (five languages: Spring Boot, FastAPI, `node:http`, ASP.NET Core, `net/http`; plus an OpenAPI linter) |
| Software Architecture | modularity, hexagonal, DDD, events, fitness functions | 27 | 12 | `dojo-java`, `dojo-python`, `dojo-node`, `dojo-dotnet`, `dojo-go` (five languages; fitness functions over the code) |
| Computer Science | from bits and caches to compilers, computability and database internals | 30 | 13 | `dojo-java`, `dojo-python`, `dojo-node`, `dojo-dotnet`, `dojo-go` (eight katas in five languages), `dojo-rust` |
| Computer Networking | Ethernet, IP, routing, TCP, DNS, TLS, firewalls, VPNs, BGP, cloud networks and troubleshooting | 28 | 12 | `dojo-python` (subnet planners, DNS and TLS parsers, firewalls, BGP and capture analysis in memory; sidequests over loopback) |
| Cyber Security | defensive application and infrastructure security | 29 | 13 | `dojo-python`, `dojo-java` (JCA) and `dojo-linux` (bash, awk); defensive and offline |
| Prompt Engineering | prompts for LLMs, from instructions to evals | 31 | 15 | `dojo-python` (prompt builders, parsers and eval harnesses; no model calls) |
| Backend Developer | HTTP, auth, data, reliability | 31 | 14 | `dojo-java`, `dojo-python`, `dojo-node`, `dojo-dotnet`, `dojo-go` (five languages, with the same HTTP stacks; plus SQLite) |
| Frontend Developer | HTML, CSS, the DOM and browser APIs, no framework | 29 | 12 | `dojo-web` (headless Chromium, axe-core, html-validate) |
| Full Stack Developer | browser to database: contracts, auth, caching, deploys, observability | 28 | 12 | `dojo-node`, `dojo-java`, `dojo-sql`, `dojo-docker` |
| DevOps & Cloud | CI/CD, Terraform, GitOps, releases, SLOs, DevSecOps | 30 | 12 | `dojo-devops` (actionlint, Terraform 1.17, promtool, amtool, bats), `dojo-linux`, `dojo-k8s` |
| Observability | metrics, PromQL, logs, alerts, tracing, the OpenTelemetry Collector, sampling, cost, SLOs, incidents | 28 | 12 | `dojo-python` (registries, propagation, samplers, evidence) and `dojo-devops` (promtool, amtool, bats) |
| AI Engineer | LLM features: APIs, RAG, tools, evals, guardrails | 28 | 13 | `dojo-python` (pytest against a fake, offline model) |
| Data Engineer | pipelines, modelling, lakes, streaming | 31 | 13 | `dojo-sql`, `dojo-python` and `dojo-data` (pyarrow, DuckDB) |

Every track has a checkpoint at the end of each phase from P1 on, the last one being its
final exam ([D046](docs/adr/D046-variable-phases-with-a-checkpoint-each.md)), plus a placement test, an interview bank and bridges from five languages. A track
has as many phases, and so as many checkpoints, as its content needs, with no fixed limit. Each
track has its own page in [docs/tracks](docs/tracks/README.md).

## Requirements

| Tool | Why |
| :--- | :--- |
| [Git](https://git-scm.com/downloads) | to get the code; your kata solutions are kept in a git repository |
| [Rust](https://rustup.rs/) (stable, via `rustup`) | the dojo is built from source |
| [Docker Desktop](https://www.docker.com/products/docker-desktop/) (running) | every kata is checked in a container |
| [VS Code](https://code.visualstudio.com/) (optional) | the dojo opens lessons and katas in it; any editor works |

You do **not** need a JDK, Maven, Python, Go, Node.js, a .NET SDK, a C++ compiler, a test browser,
PostgreSQL, kubectl or bash on your machine: every kata runs in the dojo's own images, and Docker
katas build your Dockerfile on your own Docker engine. The dojo is developed on Windows 11. It also
builds on macOS and Linux, but those platforms get less testing.

## Quick start

1. **Get the code.**

   ```bash
   git clone https://github.com/victorptoledo/learning-dojo.git
   cd learning-dojo
   ```

2. **Start Docker Desktop.**
3. **Run the dojo** from inside the `learning-dojo` folder (it reads `content/` and
   `runner-images/` from there). The first build takes a few minutes.

   ```bash
   .\dojo
   ```

   On macOS and Linux:

   ```bash
   cargo run --release --bin dojo
   ```

4. **Pick a track** with `M`, move with `↑`/`↓`, and press `Enter` on the first lesson.

The first time a step needs something (a Docker image, a VS Code extension, a tool), the dojo
shows a **Prepare** screen with ✓/✗ for each item. Press `I` to install what it can, including
building the kata images (the Java image is the biggest, about 1 GB). To build every
image up front instead:

```bash
cargo run --release --bin dojo -- runner build
```

To update later, run `git pull` and start the dojo again; it rebuilds itself.

## How it works

1. **Read the lesson.** `Enter` opens the lesson document in your editor. The detail panel shows
   the bridge from your language, the exercise and the further reading.
2. **Pass the quiz.** Press `Q`. You need 80% to complete the lesson; a failed quiz can be retried
   after you reread the lesson.
3. **Solve the kata.** `Enter` on a kata creates its folder with the statement (`README.md`), the
   starter code and a visible test, then opens it. Write the code and save: the tests run by
   themselves and the result appears in the panel. `H` reveals a hint (each one costs 10% of the
   kata's XP), and `C` re-runs the check. When a kata lists practice katas, `F` opens the next one:
   a short kata on the same skills that gives practice XP and leaves the kata itself unchanged.
4. **Pass the checkpoint.** At the end of a phase, the quiz and the integration kata together
   unlock the next phase.
5. **Keep it fresh.** Questions from finished lessons come back after 1, 3, 7, 21 and 60 days:
   the **2 Review** tab at the top counts what is due today in every track; `Enter` there reviews
   one track (`R` reviews the current one).
6. **Take a sidequest.** The **Sidequests** section below the phases (or `S`) lists the sidequests
   of the track, including the ones of other tracks that ask for it (marked ↗). A locked one says what is
   missing ("Checkpoint 1 of Linux"); `Enter` on an unlocked one creates its project folder in
   `<workspace>/<track>/sidequests/` and opens it. Saving a file checks the open stage, and the
   tests of the stages you already passed keep running. A pass gives 30 sidequest XP, commits
   the folder and adds the next stage to its `README.md`. `A` copies a prompt that asks an AI of
   your choice for a design review of the project, with the files to attach. One sidequest per
   track is marked ★ *portfolio*: once all its stages pass, `U` writes a kit to
   `<workspace>/portfolio/<slug>/` (README to finish, a GitHub Actions workflow that runs the
   contract tests, a checklist) so you can publish it on your own GitHub. It is optional and
   never graded ([guide](docs/portfolio-guide.md)).

Nothing is ticked by hand: a lesson is completed by its quiz and a kata by its tests.

### How katas are checked

Each kata runs in a container with no network, no capabilities and a time limit, using the image
of its language (see the table of tracks). A function or file you still have to write is marked
`todo` (`todo!()` in Rust, `raise NotImplementedError("todo ...")` in Python, `panic("todo ...")`
in Go, `throw std::logic_error("todo ...")` in C++, and so on), and the panel shows it as "not
written yet" instead of a failure.

Some subjects are checked in special ways: Docker katas build your `Dockerfile` on your own Docker
engine, Kubernetes katas render and validate manifests with no cluster, AWS and DevOps katas run
offline with no account, Frontend katas run in a headless browser, and Data Structures &
Algorithms katas time some tests on large inputs. Every image and how to try a kata by hand are in
[docs/runner-images.md](docs/runner-images.md).

**Where your things live.** All of these stay on your machine and are never pushed:

| What | Where |
| :--- | :--- |
| Progress (XP, completions, reviews) | `~/.dojo/dojo.db` (SQLite) |
| Settings | `~/.dojo/config.toml` (optional) |
| Kata solutions, lesson answers, AI prompts | your workspace, a git repository: `~/dojo-workspace` (on Windows, `C:\Users\<you>\dojo-workspace`) |

## Keys

The track screen is one tree ([D090](docs/adr/D090-one-tree-navigation-and-themes.md)): the
phases fold, only the one with your next node starts open, and below them come the Sidequests,
Practice exams, Interview prep and Placement test of the track. The tabs at the top are `1` Track,
`2` Review (what is due today in every track), `3` Exams, `4` Career, `5` Search and `,` Settings
(colour theme, simple icons, bridge language). The footer lists the keys for the selected row;
`?` lists them all. Every key:

| Key | Action |
| :--- | :--- |
| `M` or `T` | Choose a track (grouped by your career, then by category; `Tab` keeps only started tracks) |
| `↑`/`↓` or `k`/`j` | Move through the tree |
| `→` / `←` | Open or close a phase or section |
| `Enter` | Open the lesson document, create and open the kata folder, fold a phase, or start a section |
| `O` | Open the kata folder again |
| `Q` | Take the quiz of the lesson or checkpoint (practice only in phases you have not reached) |
| `C` | Check the kata now |
| `H` | Reveal the next kata hint |
| `F` | Open the next practice kata of a kata or checkpoint |
| `S` | Sidequests of the track (`Enter` starts or opens one, `C` checks its open stage, `A` copies an AI design review prompt, `U` writes the publish kit of a finished ★ portfolio sidequest) |
| `A` | Lesson exercise: write `ANSWER.md`, then check it against what a good answer covers. Kata: copy an AI review prompt |
| `R` | Spaced review of the track's due questions (`2` lists every track) |
| `X` or `3` | Certification practice exams |
| `P` | Placement test (on a track you have not started) |
| `/` or `5` | Study a topic across every track |
| `I` | Mock technical interview |
| `B` | Pick the language bridges are explained from |
| `L` | Switch the kata to another language (katas offered in several languages) |
| `G` or `4` | Career paths and next steps |
| `,` | Settings: colour theme, simple icons, bridge language |
| `?` | Every key |
| `PgUp` / `PgDn` | Scroll the detail panel |
| `Esc` | Quit (progress is saved) |

**In a quiz:** `1`–`9` picks an option, typing answers a text question, `Enter` confirms, and `Esc`
leaves. Before your first answer nothing is recorded; after it, leaving counts as an attempt,
because the explanations were already shown.

**In a mock interview:** `Space` reveals what a strong answer covers, and `1`/`2`/`3` rates your
answer (covered, partly, missed). `W` opens the answers file and `E` copies a prompt that asks an
AI to evaluate your written answers. `P` copies the interview for an AI interviewer instead.

## Commands

```bash
.\dojo                          # the TUI (on macOS/Linux: cargo run --release --bin dojo -- <args>)
.\dojo vscode                   # write dojo.code-workspace (lessons + solutions) and open it in VS Code
.\dojo doctor rust              # check that this machine has everything the Rust track needs
.\dojo runner build             # build the kata images in runner-images/
.\dojo runner prune             # free disk space: remove the katas' build caches (Docker volumes)
.\dojo content validate         # check every track against the schemas and rules (--strict: warnings fail)
.\dojo content verify-katas     # every kata and sidequest stage: the reference must pass and the starter must fail (--track <id>, --only <text>); every language of a kata, with its naive version caught only by structure tests
.\dojo --dev                    # dev mode: tick or undo any node, ignoring the rules
```

On Windows, `dojo.cmd` builds the app and runs a copy of the binary, so a dojo left open never
blocks the next build. Only one dojo runs at a time: opening a second one offers to close the first.

## Configuration

`~/.dojo/config.toml` is optional:

```toml
workspace = 'D:\katas'                # where your kata solutions go
editor = 'code'                       # any command that opens a folder or a file
```

On Windows, the default workspace used to be `C:\dev\dojo-workspace`. If that folder exists, the
dojo keeps using it, so your solutions stay where they are. To move them, close the dojo and move
the whole folder to `C:\Users\<you>\dojo-workspace`, or anywhere else and set `workspace`.

The default editor is VS Code if it is installed, then IntelliJ, then the file explorer. Editors
like VS Code, Cursor or Antigravity open the kata folder and its files in one window. IntelliJ
(`idea64.exe`) opens the folder as a project.

**VS Code workspace (recommended).** `.\dojo vscode` opens one window with these roots:
**📖 Lessons**, the course (read-only, with answers and grading tests hidden), and
**🥋 Solutions**, your katas, plus one root for each phase you have started (**🥋 Rust · P1**), in
track order. Markdown opens as a preview, rust-analyzer knows every Rust kata, the
recommended extensions are suggested, and a **Dojo** task starts the dojo in VS Code's terminal.

## Troubleshooting

| Problem | Fix |
| :--- | :--- |
| Checks fail because Docker is not reachable | Start Docker Desktop and wait until it says it is running, then press `C`. |
| A `dojo-…` image is missing | Press `I` on the Prepare screen, or run `.\dojo runner build`. |
| A bash kata fails with `$'\r': command not found` | The script was saved with Windows line ends. The dojo copes, but real servers will not: save `.sh` files with LF (the VS Code workspace does this for you). |
| `cargo` is not found | Install Rust with `rustup` and open a new terminal. |
| The first check of a Docker kata is slow | It pulls the kata's base images once (for example `golang`, `alpine`, `distroless`); later checks reuse them. |
| The first start is slow | The first build compiles the whole app and the first check of each language builds its image. Later starts are fast. |
| The dojo says another one is running | Close the other window, or let the dojo close it for you. |

## Documentation

| Document | What it covers |
| :--- | :--- |
| [docs/architecture.md](docs/architecture.md) | how the dojo works |
| [docs/content-guide.md](docs/content-guide.md) | writing tracks, katas, sidequests and exams |
| [docs/runner-images.md](docs/runner-images.md) | the kata images |
| [docs/contributing.md](docs/contributing.md) | building, testing, branches and commits |
| [docs/tracks/](docs/tracks/README.md) | one page per track |
| [docs/adr/](docs/adr/README.md) | why things are the way they are |

Content and code are in English. The kata reference solutions live in `content/` (`kata/reference`):
if you are here to learn, try the hints before you peek.

## License

The code and content written for this project are available under the [MIT License](LICENSE).
Third-party sites, tools and materials it links to or uses keep their own terms.
