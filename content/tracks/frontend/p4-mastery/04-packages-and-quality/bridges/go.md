---
from: go
status: draft
concept: "Packages and code quality"
from_way: "go.mod with minimal version selection, go.sum hashes, gofmt and go vet built in."
native_way: "npm's highest-in-range resolution, lockfiles with integrity hashes, and separate linting and formatting tools."
sensei_tip: "Go picks the minimum version that satisfies everyone, so builds are stable without a lockfile; npm picks the highest in range, so it needs one. gofmt settled formatting debates the way Prettier does."
---

| Go | Frontend |
| --- | --- |
| `go.mod` | `package.json` |
| `go.sum` | lockfile `integrity` |
| minimal version selection | highest version in range |
| `go vet`, staticcheck | ESLint |
| `gofmt` | Prettier |
