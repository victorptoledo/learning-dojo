---
from: go
status: draft
concept: "Working on GitHub"
from_way: "Makefiles run locally and binaries built on a developer's machine."
native_way: "Workflows that run go test -race and golangci-lint on pull requests and build release binaries from tags."
sensei_tip: "GoReleaser in a tag-triggered workflow builds binaries for every platform, writes the changelog and creates the GitHub release in one step."
---

| Go habit | GitHub |
| --- | --- |
| `make test` | a `pull_request` workflow |
| a `go.mod` toolchain line | `actions/setup-go` with `go-version-file` |
| hand-built release binaries | GoReleaser on `push: tags` |
| pkg.go.dev docs | generated automatically from tags |
| govulncheck runs | Dependabot and a scheduled workflow |
