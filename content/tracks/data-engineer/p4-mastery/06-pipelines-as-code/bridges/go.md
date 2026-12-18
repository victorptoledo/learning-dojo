---
from: go
status: draft
concept: "CI/CD for data"
from_way: "Building binaries in CI and deploying them with infrastructure in Terraform."
native_way: "The same pipeline for data: build what changed, test it, plan infrastructure, apply from main."
sensei_tip: "Terraform and most of its providers are written in Go; the plan-then-apply workflow you know from services is exactly what data platforms need for warehouses and grants."
---

| Go service | Data platform |
| --- | --- |
| `go build ./...` with the build cache | slim CI over modified models |
| `go test` | data and unit tests |
| `terraform plan` on PR | the same for warehouses, roles, buckets |
| canary release | blue/green or write-audit-publish |
