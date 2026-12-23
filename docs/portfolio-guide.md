# Publishing a sidequest as a portfolio project

Some sidequests are good enough to show to a recruiter: one per track, marked `portfolio` in the
dojo ([D093](adr/D093-portfolio-sidequests.md)). When you finish one, you may publish it on your
own GitHub. It is optional, it changes nothing in your progress, and the dojo never does it for
you: it stays offline, and the repository is yours.

This guide says what turns a finished exercise into a repository someone wants to read.

## The portfolio sidequests

| Track | Sidequest | Level | Pitch |
|---|---|---|---|
| ai-engineer | [Assistant in production](../content/tracks/ai-engineer/sidequests/assistant-ops/README.md) | N3 | Routing, caching and safety checks that keep an AI assistant cheap, fast and safe |
| api-design | [Webhook relay](../content/tracks/api-design/sidequests/webhook-relay/README.md) | N3 | Signed webhooks with retries, dead letters and secret rotation |
| aws | [Event sign-ups](../content/tracks/aws/sidequests/event-signups/README.md) | N3 | A serverless sign-up API on Lambda and DynamoDB that never overbooks |
| backend | [URL shortener in production](../content/tracks/backend/sidequests/url-shortener/README.md) | N4 | A Go URL shortener taken from an empty folder to Kubernetes manifests with TLS |
| computer-science | [LSM store](../content/tracks/computer-science/sidequests/lsm-store/README.md) | N4 | An LSM storage engine with sorted tables, Bloom filters and compaction |
| cpp | [Minimal HTTP server](../content/tracks/cpp/sidequests/http-server/README.md) | N4 | An HTTP/1.1 server on POSIX sockets, clean under the sanitizers |
| cyber-security | [Supply chain guard](../content/tracks/cyber-security/sidequests/supply-chain-guard/README.md) | N3 | Tamper-evident audit logs and Sigma-style detection rules for a small security team |
| data-engineer | [Asset platform](../content/tracks/data-engineer/sidequests/asset-platform/README.md) | N4 | The control plane of a data platform: partitions, retries and anomaly checks |
| datastructures-and-algorithms | [In-memory database](../content/tracks/datastructures-and-algorithms/sidequests/memory-db/README.md) | N4 | A small in-memory database with skip lists, secondary indexes and a planner |
| design-patterns | [Smell radar](../content/tracks/design-patterns/sidequests/smell-radar/README.md) | N4 | A tool that ranks what to refactor in a legacy Java codebase, with evidence |
| devops | [SLOs as code](../content/tracks/devops/sidequests/slo-as-code/README.md) | N3 | SLOs as code: Prometheus burn-rate alerts and Grafana dashboards from one YAML file |
| frontend | [Feedback widget](../content/tracks/frontend/sidequests/feedback-widget/README.md) | N4 | An accessible star-rating web component, ready for a design system |
| git | [Mini-git on plumbing](../content/tracks/git/sidequests/mini-git/README.md) | N4 | Git's core rebuilt in bash from plumbing commands alone |
| go | [Reverse proxy with rate limiting](../content/tracks/go/sidequests/reverse-proxy/README.md) | N3 | An HTTP reverse proxy with per-client rate limiting, path routing and timeouts |
| java | [Time-series store](../content/tracks/java/sidequests/metrics-store/README.md) | N4 | An in-memory time-series store with Gorilla compression, safe under virtual threads |
| linux | [Service supervisor](../content/tracks/linux/sidequests/service-supervisor/README.md) | N4 | A process supervisor in bash with restart policies, readiness and log rotation |
| networking | [Egress proxy](../content/tracks/networking/sidequests/egress-proxy/README.md) | N3 | A SOCKS5 egress proxy with allow-lists, DNS rebinding protection and a JSON access log |
| nodejs | [Event ingestion service](../content/tracks/nodejs/sidequests/ingest-service/README.md) | N4 | An NDJSON ingestion service with real backpressure and Prometheus metrics |
| observability | [Trace explorer](../content/tracks/observability/sidequests/trace-explorer/README.md) | N3 | A trace viewer for OpenTelemetry files: critical path, service map and a one-file HTML waterfall, with no server |
| postgresql | [Ledger](../content/tracks/postgresql/sidequests/ledger/README.md) | N4 | A double-entry ledger that PostgreSQL itself keeps balanced under concurrency |
| prompt-engineering | [Agent harness](../content/tracks/prompt-engineering/sidequests/agent-harness/README.md) | N4 | An agent harness with file tools, budgets and an offline evaluation loop |
| python | [Feature flag service](../content/tracks/python/sidequests/flag-service/README.md) | N4 | A feature flag package with typed rules, a CLI and a FastAPI service |
| react | [Help desk](../content/tracks/react/sidequests/help-desk/README.md) | N4 | A help desk app on React alone, with its own router and Suspense |
| rust | [TCP key-value server](../content/tracks/rust/sidequests/kv-server/README.md) | N4 | kvd, a crash-safe key-value server with its own line protocol |
| software-architect | [Order events](../content/tracks/software-architect/sidequests/order-events/README.md) | N3 | An event-sourced order service with snapshots and event upcasters |
| spring-boot | [Ticket sales without overbooking](../content/tracks/spring-boot/sidequests/ticket-sales/README.md) | N4 | Event ticketing that never sells a seat twice, even with many buyers at once |
| sql | [Seat booking](../content/tracks/sql/sidequests/seat-booking/README.md) | N4 | A theatre box office that never oversells, proven by racing real sessions |
| system-design | [Event broker](../content/tracks/system-design/sidequests/event-broker/README.md) | N3 | A small Kafka: partitions, consumer groups and exactly-once effects |
| typescript | [Monorepo with a shared package](../content/tracks/typescript/sidequests/monorepo/README.md) | N4 | Tally, an expense tracker built as a typed npm workspaces monorepo |

## What a reviewer looks for

Someone who opens your repository spends a minute or two on it. In that time they want to know
what it is, whether it works, and how you think.

1. **The README answers three questions in the first screen:** what it is (one sentence: the
   sidequest's pitch is a good start), how to run it (one command), and how you know it works
   (the CI badge and the test command).
2. **CI is green from the first push.** A red or missing badge reads as abandoned.
3. **The decisions are written down.** A short "Design decisions" section with two to four
   choices you made and what you gave up for each. This is what you will be asked about in an
   interview, so write what you would say.
4. **The history is readable.** Small commits with messages that say why.
5. **It is honest about where it came from.** One line: "Started as a sidequest of the Learning
   Dojo; the brief is the dojo's, the code is mine." Nobody minds a course project; everybody
   minds finding out later.

## With the dojo's kit

On a finished portfolio sidequest (★), press `U`, in the tree or on the sidequest screen. The
dojo writes `<workspace>/portfolio/<slug>/`, once, and never touches it again:

- a copy of your solution, without the dojo's brief and build output;
- `README.md`, filled with the pitch, how to run it, the stages as features and the skills,
  with "Design decisions" left for you;
- `.dojo-checks/<image>/`, the contract tests of every stage, grouped by runner image;
- `.github/workflows/ci.yml`, one job per image: it builds the dojo's runner image from this
  repository and runs the tests in it, as the dojo does. Stages that build a Docker image are
  checked only in the dojo, and `PUBLISH.md` says which;
- `.gitignore` with the usual build folders and `.env`;
- `PUBLISH.md`, the steps below as a checklist with the commands.

It also copies a prompt that asks an AI to read the README the way a reviewer would. Then follow
`PUBLISH.md`. The steps below are the same, by hand.

## Steps

1. **Make a new folder outside the dojo's workspace** and copy your solution into it, without
   the dojo's `README.md` (it is the brief, rewritten by the dojo).
2. **Bring the tests.** The dojo's contract tests are not in your folder: copy them from each
   stage's `tests/` in the sidequest's content folder, and add at least one test of your own.
3. **Start a fresh history.** The dojo's commits say `passed (6/6 tests)`; start with
   `git init` and write your own messages. [Conventional Commits](https://www.conventionalcommits.org/)
   (`feat:`, `fix:`, `docs:`, `test:`) keep them consistent.
4. **Write the README** (below).
5. **Add CI.** A GitHub Actions workflow that installs the toolchain of the sidequest's image and
   runs the tests on every push and pull request. Add its badge to the README.
6. **Check for secrets** before the first push: no `.env`, keys, tokens or personal data in any
   file or fixture. [gitleaks](https://github.com/gitleaks/gitleaks) finds most of them.
7. **Create the repository as private**, push, wait for green CI, read it once as a stranger
   would, then make it public. With the GitHub CLI:
   `gh repo create <name> --private --source . --push`.
8. **Go one step beyond the dojo.** Each portfolio sidequest lists `ideas` in its
   `sidequest.yaml` (a deploy, a benchmark, a diagram). One of them makes the project yours.

## README outline

```markdown
# <Name>

<The pitch, in one sentence.>

[CI badge]

## Run it

<the run command, and what you should see>

## What it does

<one line per stage of the sidequest, as features>

## Design decisions

- **<Choice>.** <Why, and what it costs.>

## Tests

<how to run them, and what they cover>

## What I would do next

<one or two ideas>

---
Started as a sidequest of the [Learning Dojo](https://github.com/victorptoledo/learning-dojo);
the brief is the dojo's, the code is mine.
```

## What not to publish

- Secrets, `.env` files, tokens, and personal data in fixtures.
- The dojo's `reference/` solutions. They are never in your workspace; do not copy them from the
  content folder either.
- Generated files and build output (`target/`, `node_modules/`, `.venv/`, `build/`): use a
  `.gitignore` for the language.
