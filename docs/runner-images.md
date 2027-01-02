# Runner images

Every kata, checkpoint kata and sidequest stage is checked inside one of the 16 Docker images in
[`runner-images/`](../runner-images/). Build them all with `.\dojo runner build` (about 3 minutes);
the Prepare screen builds a missing one on demand. Why Docker: [D009](adr/D009-katas-run-in-docker.md).

## Rules every image follows

- **One result format.** Each image prints its results in the `cargo test` format
  (`test name ... ok|FAILED` plus failure blocks), so `dojo-runner` has a single parser.
- **Offline.** Every check runs with `--network none --cpus 2 --memory 1g --pids-limit 256
  --cap-drop ALL --security-opt=no-new-privileges --log-driver none`, as user `dojo` (uid 10001),
  killed after the kata's `timeout_secs`. The image's command runs under `--init` and `timeout` (so every image
  needs coreutils), which ends the container a few seconds later even if the dojo is gone. Of a very
  long output only the first and last 2 MiB are kept. Libraries and tools are baked in when the image is built; tools downloaded
  from the internet are pinned by SHA-256, and so are the base images. Dependabot proposes newer
  base images once a month.
- **Hidden tests stay hidden.** The check runs on a staged copy of the learner's folder plus the
  grading tests, never in the workspace itself.
- **Unwritten code is not a failure.** Starters mark what is left with a `todo` marker
  (`todo!()`, `raise NotImplementedError("todo ...")`, `panic("todo ...")`,
  `throw new UnsupportedOperationException("todo ...")`, `throw std::logic_error("todo ...")`),
  and the panel shows it as "not written yet".
- **Linters count as tests** where the language has them, so a lint failure fails the check.

## Catalogue

| Image | Base | What it runs | Used by |
|---|---|---|---|
| `dojo-rust` | `rust:1.100-slim` | `cargo test`; clippy and rustfmt installed | Rust, Computer Science |
| `dojo-java` | `eclipse-temurin:25-jdk` | `javac`, JUnit 6 console launcher, `DojoReport.java`; five library sets picked from the kata's `pom.xml` ([D021](adr/D021-dojo-java-library-sets-by-pom.md)); `--release <n>` for `src/main` when the `pom.xml` pins an older `maven.compiler.release`, with the tests compiled after it on the JDK's release ([D092](adr/D092-version-node-template-and-pinned-language-level.md)) | Java, Spring Boot, Backend, System Design, DSA, Design Patterns, API Design, Software Architecture, Computer Science, Cyber Security, Full-Stack |
| `dojo-python` | `python:3.15-slim-trixie` | pytest, ruff (one ruff test per module, with the target version from `requires-python`); FastAPI, Pydantic and httpx for sidequests | Python, Prompt Engineering, AI Engineer, Computer Science, Computer Networking, Cyber Security, Data Engineer, Design Patterns, System Design, DSA, Software Architecture, API Design, Backend, Observability |
| `dojo-data` | `python:3.15-slim-trixie` | `dojo-python` plus pyarrow and DuckDB | Data Engineer |
| `dojo-go` | `golang:1.27-trixie` | `go build`, `go test -race` through `test2json`, `go vet`, `gofmt` on every package | Go, Design Patterns, System Design, DSA, Software Architecture, API Design, Backend, Computer Science |
| `dojo-node` | `node:26-trixie-slim` | TypeScript 7 `tsc` in strict mode, then `node:test`; links npm workspaces for monorepos | TypeScript, Node.js, Full-Stack, Design Patterns, System Design, DSA, Software Architecture, API Design, Backend, Computer Science |
| `dojo-react` | `node:26-trixie-slim` | `tsc` with React 19 types, Testing Library and `user-event` in jsdom | React |
| `dojo-web` | `node:26-trixie-slim` | headless Chromium (playwright-core), axe-core, html-validate, `node:test` | Frontend, Full-Stack |
| `dojo-dotnet` | `mcr.microsoft.com/dotnet/sdk:10.0` | .NET 10 build and xUnit v3, NuGet restored at build time, all feeds cleared; a kata whose `Dojo.csproj` uses the web SDK is built with `Dojo.Web.csproj` (ASP.NET Core with its in-memory test server, SQLite) | Design Patterns, System Design, DSA, Software Architecture, API Design, Backend, Computer Science ([D079](adr/D079-katas-in-several-languages.md)) |
| `dojo-cpp` | `gcc:16` | C++23 (or the standard the kata's `CMakeLists.txt` pins) with warnings on, GoogleTest under AddressSanitizer and UBSan (ThreadSanitizer for concurrency), clang-tidy, clang-format | C++ |
| `dojo-linux` | `debian:trixie-slim` | `bash -n`, bats (assert, support, file), ShellCheck, git ([D023](adr/D023-bash-katas-tested-with-bats.md)) | Linux, Git, Cyber Security, DevOps |
| `dojo-sql` | `debian:trixie-slim` | a throwaway PostgreSQL 19 per check, fixtures loaded, every test rolled back; `play` opens psql | SQL, PostgreSQL, Data Engineer, Full-Stack, Java sidequest |
| `dojo-docker` | `debian:trixie-slim` (+ hadolint) | hadolint and bats over an image built on the host engine ([D026](adr/D026-images-for-docker-sql-python.md)) | Docker, Full-Stack, Backend |
| `dojo-k8s` | `debian:trixie-slim` | `kustomize build`, `helm template`, kubeconform against Kubernetes 1.38, bats policies; no cluster | Kubernetes, DevOps, Backend |
| `dojo-aws` | `python:3.15-slim-trixie` | cfn-lint, cfn-guard, the dojo's IAM policy evaluator, boto3 with moto; no account | AWS |
| `dojo-devops` | `debian:trixie-slim` | actionlint (+ ShellCheck), Terraform 1.17 with local providers, promtool, amtool, bats | DevOps, Observability, Rust sidequest |

The "Used by" column is a guide; each track page in [tracks/](tracks/README.md) lists the images its
katas actually use.

## Docker katas

Docker katas cannot run their subject inside a container without privileges, so they use a profile
of their own ([D026](adr/D026-images-for-docker-sql-python.md)): the learner's `Dockerfile` is built
on the host engine with no network, 2 GB of memory and 2 CPUs per step (when Docker has
`docker build --resource`) and a throwaway tag, run once with no network, no capabilities
and small limits, and then `dojo-docker` checks what was observed. The image and container are
removed afterwards. The Docker socket is never mounted into learner code. A
`# syntax=` line may only name `docker/dockerfile`, because Docker runs that image as the builder
with network. The Dockerfile may only use `alpine`, `golang`,
`gcr.io/distroless/static-debian13` (any tag or digest) and `scratch`; BuildKit refuses any other
image, in `FROM`, `COPY --from` or `RUN --mount`. An exercise that needs another image adds it to
`BASE_IMAGES` in `crates/dojo-runner/src/image_check.rs`. If the dojo is
killed halfway, a loop in the learner's container ends after 600 s of CPU time; one that is only
waiting stays (at most 256 MB) until a dojo is open again.

## Trying a kata by hand

```bash
docker run -it --rm --network none -v "${PWD}:/work" dojo-sql play     # psql on a SQL kata's tables
docker run --rm -p 127.0.0.1:8080:8080 -v "${PWD}:/work" dojo-web serve         # a Frontend kata at http://localhost:8080/
```

## Adding an image

1. Add `runner-images/<name>/Dockerfile` and its check script. The script must print `cargo test`
   style results and treat a build or parse error as "the code does not compile".
2. Add the language to `KataLanguage` in `dojo-core` so the app knows which files to open and what
   goes into the review prompt.
3. Record the choice in a decision ([docs/adr](adr/README.md)) and add a row to this table.
4. Run `.\dojo runner build` and `.\dojo content verify-katas --track <id>`.
