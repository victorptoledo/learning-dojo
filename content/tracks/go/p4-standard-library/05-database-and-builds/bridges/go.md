---
from: go
status: draft
concept: "database/sql, varargs and builds"
from_way: "Calling a REST API or an ORM, constructors with long parameter lists, one build for every environment."
native_way: "database/sql directly with context, NULL handling and transactions, functional options, build tags for test tiers, and stamped binaries."
sensei_tip: "go vet does not notice an unclosed rows or a missing rows.Err check; the sqlclosecheck and rowserrcheck linters in golangci-lint do, and are worth enabling."
---

| Habit | Better |
| --- | --- |
| `db` opened per request | one `*sql.DB` per process |
| `Query` without context | `QueryContext` |
| `fmt.Sprintf` into SQL | placeholders |
| long constructor | `...Option` |
| slow tests always run | `//go:build integration` |
| "which build is this?" | `go version -m`, `ReadBuildInfo` |
