# D009 Katas run in Docker from day one

- **Status:** accepted
- **Date:** 2026-11-14
- **Area:** kata environments

## Context

Katas must be checked by real tests without installing every language on the learner's machine, and the learner's code must not touch the host.

## Decision

- Each runtime has an image in `runner-images/` with its test runner and linters (catalogue: [runner-images.md](../runner-images.md)).
- A check runs with no network, CPU, memory and time limits. It works on a throwaway copy of the learner's folder with the hidden tests added; the workspace itself is never mounted.
- The Docker track has its own profile: the learner's image is built on the host Docker with a throwaway tag, linted with hadolint, checked (size, non-root user, health check) and deleted. No privileged container, and the Docker socket is never mounted into learner code.

## Consequences

- Nothing but Docker is needed on the machine. Without Docker running, only lessons and quizzes work.
- 16 images take about 3 minutes to build (`dojo runner build`), and Docker Desktop is required on Windows.

## Alternatives considered

- Local toolchains: faster, but no isolation and every language must be installed.
- Docker only from a later milestone: superseded by this decision.
